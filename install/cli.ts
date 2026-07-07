import {
  cpSync,
  existsSync,
  lstatSync,
  mkdirSync,
  readdirSync,
  readlinkSync,
  rmSync,
  symlinkSync,
} from "node:fs";
import { homedir } from "node:os";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import {
  COMPONENT_NAMES,
  type ComponentName,
  getPlatform,
  parsePlatformIds,
  PLATFORMS,
  type PlatformId,
  type InstallScope,
} from "./platforms.js";

const TEMPLATE_PREFIX = "_template";
const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");

export interface InstallOptions {
  readonly platforms: readonly PlatformId[];
  readonly scope: InstallScope;
  readonly projectDir: string;
  readonly mode: "symlink" | "copy";
  readonly dryRun: boolean;
  readonly excludeTemplates: boolean;
}

interface InstallAction {
  readonly component: ComponentName;
  readonly platform: PlatformId;
  readonly source: string;
  readonly target: string;
}

function expandHome(path: string): string {
  if (!path.startsWith("~")) {
    return path;
  }

  return join(homedir(), path.slice(2));
}

function resolveTargetPath(
  template: string,
  scope: InstallScope,
  projectDir: string,
): string {
  if (scope === "global") {
    return expandHome(template);
  }

  return resolve(projectDir, template);
}

function isTemplateName(name: string): boolean {
  return name === TEMPLATE_PREFIX || name.startsWith(`${TEMPLATE_PREFIX}.`);
}

function listSkillDirectories(
  sourceDir: string,
  excludeTemplates: boolean,
): string[] {
  if (!existsSync(sourceDir)) {
    return [];
  }

  return readdirSync(sourceDir, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name)
    .filter((name) => !excludeTemplates || !isTemplateName(name));
}

function listAgentFiles(
  sourceDir: string,
  excludeTemplates: boolean,
): string[] {
  if (!existsSync(sourceDir)) {
    return [];
  }

  return readdirSync(sourceDir, { withFileTypes: true })
    .filter((entry) => entry.isFile() && entry.name.endsWith(".md"))
    .map((entry) => entry.name)
    .filter((name) => !excludeTemplates || !isTemplateName(name));
}

function listFlatFiles(sourceDir: string): string[] {
  if (!existsSync(sourceDir)) {
    return [];
  }

  return readdirSync(sourceDir, { withFileTypes: true })
    .filter((entry) => entry.isFile() && entry.name !== ".gitkeep")
    .map((entry) => entry.name);
}

function agentTargetName(fileName: string, extension?: string): string {
  if (!extension) {
    return fileName;
  }

  const baseName = fileName.replace(/\.md$/u, "");
  return `${baseName}${extension}`;
}

function collectActions(options: InstallOptions): InstallAction[] {
  const actions: InstallAction[] = [];

  for (const platformId of options.platforms) {
    const platform = getPlatform(platformId);
    const targets =
      options.scope === "global" ? platform.global : platform.project;

    for (const component of COMPONENT_NAMES) {
      const targetDef = targets[component];
      if (!targetDef) {
        continue;
      }

      const sourceRoot = join(REPO_ROOT, component);
      const targetRoot = resolveTargetPath(
        targetDef.path,
        options.scope,
        options.projectDir,
      );

      if (component === "skills") {
        for (const skillName of listSkillDirectories(
          sourceRoot,
          options.excludeTemplates,
        )) {
          actions.push({
            component,
            platform: platformId,
            source: join(sourceRoot, skillName),
            target: join(targetRoot, skillName),
          });
        }
        continue;
      }

      if (component === "agents") {
        for (const fileName of listAgentFiles(
          sourceRoot,
          options.excludeTemplates,
        )) {
          actions.push({
            component,
            platform: platformId,
            source: join(sourceRoot, fileName),
            target: join(
              targetRoot,
              agentTargetName(fileName, targetDef.agentExtension),
            ),
          });
        }
        continue;
      }

      for (const fileName of listFlatFiles(sourceRoot)) {
        actions.push({
          component,
          platform: platformId,
          source: join(sourceRoot, fileName),
          target: join(targetRoot, fileName),
        });
      }
    }
  }

  return actions;
}

function ensureParentDir(targetPath: string, dryRun: boolean): void {
  const parent = dirname(targetPath);
  if (dryRun || existsSync(parent)) {
    return;
  }

  mkdirSync(parent, { recursive: true });
}

function removeExisting(targetPath: string, dryRun: boolean): void {
  if (!existsSync(targetPath) || dryRun) {
    return;
  }

  rmSync(targetPath, { recursive: true, force: true });
}

function installEntry(
  source: string,
  target: string,
  mode: "symlink" | "copy",
  dryRun: boolean,
): void {
  ensureParentDir(target, dryRun);

  if (existsSync(target)) {
    const stat = lstatSync(target);
    if (stat.isSymbolicLink()) {
      const linked = resolve(dirname(target), readlinkSync(target));
      if (linked === source) {
        return;
      }
    }

    removeExisting(target, dryRun);
  }

  if (dryRun) {
    return;
  }

  if (mode === "symlink") {
    const sourceStat = lstatSync(source);
    symlinkSync(source, target, sourceStat.isDirectory() ? "dir" : "file");
    return;
  }

  cpSync(source, target, { recursive: true });
}

export function runInstall(options: InstallOptions): number {
  const actions = collectActions(options);

  if (actions.length === 0) {
    console.log("Nothing to install. Add skills or agents under the repo root.");
    return 0;
  }

  console.log(
    `${options.dryRun ? "[dry-run] " : ""}Installing from ${REPO_ROOT}`,
  );
  console.log(
    `Scope: ${options.scope}${options.scope === "project" ? ` (${options.projectDir})` : ""}`,
  );
  console.log(`Mode: ${options.mode}`);
  console.log(`Platforms: ${options.platforms.join(", ")}`);
  console.log("");

  for (const action of actions) {
    const relSource = relative(REPO_ROOT, action.source);
    const label = `${action.platform}/${action.component}`;
    console.log(`${options.dryRun ? "would link" : "link"} ${label}`);
    console.log(`  ${relSource} -> ${action.target}`);
    installEntry(action.source, action.target, options.mode, options.dryRun);
  }

  console.log("");
  console.log(`Done. ${actions.length} item(s) processed.`);
  return 0;
}

export function printHelp(): void {
  console.log(`cursor-command installer

Usage:
  npm run deploy
  npm run install:agents -- [options]
  npx tsx install/cli.ts [options]

Options:
  --platform <ids>     Comma-separated platform ids or "all"
                       (${PLATFORMS.map((p) => p.id).join(", ")})
  --global             Install to user home (default)
  --project [dir]      Install into a project directory (default: cwd)
  --copy               Copy files instead of symlinking
  --dry-run            Show actions without writing
  --include-templates  Install _template skill/agent
  --list-platforms     Show supported platforms and paths
  -h, --help           Show this help

Examples:
  npm run deploy
  npm run install:agents -- --platform cursor,claude --global
  npm run install:agents -- --platform copilot --project ./my-app
  npm run install:agents -- --platform cursor --dry-run
`);
}

export function printPlatforms(): void {
  for (const platform of PLATFORMS) {
    console.log(`${platform.id} (${platform.label})`);
    console.log("  global:");
    for (const [component, target] of Object.entries(platform.global)) {
      console.log(`    ${component}: ${target.path}`);
    }
    console.log("  project:");
    for (const [component, target] of Object.entries(platform.project)) {
      console.log(`    ${component}: ${target.path}`);
    }
    console.log("");
  }
}

export function parseArgs(argv: readonly string[]): InstallOptions | "help" | "list-platforms" {
  let platforms: PlatformId[] = ["cursor", "claude", "opencode", "copilot"];
  let scope: InstallScope = "global";
  let projectDir = process.cwd();
  let mode: "symlink" | "copy" = "symlink";
  let dryRun = false;
  let excludeTemplates = true;

  for (let index = 0; index < argv.length; index += 1) {
    const arg = argv[index];

    if (arg === "-h" || arg === "--help") {
      return "help";
    }

    if (arg === "--list-platforms") {
      return "list-platforms";
    }

    if (arg === "--global") {
      scope = "global";
      continue;
    }

    if (arg === "--project") {
      scope = "project";
      const next = argv[index + 1];
      if (next && !next.startsWith("-")) {
        projectDir = resolve(next);
        index += 1;
      }
      continue;
    }

    if (arg === "--platform") {
      const value = argv[index + 1];
      if (!value) {
        throw new Error("--platform requires a value");
      }
      platforms = parsePlatformIds(value);
      index += 1;
      continue;
    }

    if (arg === "--copy") {
      mode = "copy";
      continue;
    }

    if (arg === "--dry-run") {
      dryRun = true;
      continue;
    }

    if (arg === "--include-templates") {
      excludeTemplates = false;
      continue;
    }

    throw new Error(`Unknown argument: ${arg}`);
  }

  return {
    platforms,
    scope,
    projectDir,
    mode,
    dryRun,
    excludeTemplates,
  };
}

export function main(argv: readonly string[]): number {
  const parsed = parseArgs(argv);

  if (parsed === "help") {
    printHelp();
    return 0;
  }

  if (parsed === "list-platforms") {
    printPlatforms();
    return 0;
  }

  return runInstall(parsed);
}

const isDirectRun = process.argv[1] !== undefined
  && resolve(process.argv[1]) === fileURLToPath(import.meta.url);

if (isDirectRun) {
  try {
    process.exit(main(process.argv.slice(2)));
  } catch (error: unknown) {
    const message = error instanceof Error ? error.message : String(error);
    console.error(message);
    process.exit(1);
  }
}
