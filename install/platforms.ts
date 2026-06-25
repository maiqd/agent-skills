export const COMPONENT_NAMES = [
  "skills",
  "agents",
  "commands",
  "rules",
  "hooks",
  "mcp",
] as const;

export type ComponentName = (typeof COMPONENT_NAMES)[number];

export const PLATFORM_IDS = [
  "cursor",
  "claude",
  "opencode",
  "copilot",
  "codex",
  "agents",
] as const;

export type PlatformId = (typeof PLATFORM_IDS)[number];

export type InstallScope = "global" | "project";

export interface ComponentTarget {
  readonly path: string;
  readonly agentExtension?: string;
}

export interface PlatformDefinition {
  readonly id: PlatformId;
  readonly label: string;
  readonly global: Partial<Record<ComponentName, ComponentTarget>>;
  readonly project: Partial<Record<ComponentName, ComponentTarget>>;
}

export const PLATFORMS: readonly PlatformDefinition[] = [
  {
    id: "cursor",
    label: "Cursor",
    global: {
      skills: { path: "~/.cursor/skills" },
      agents: { path: "~/.cursor/agents" },
      rules: { path: "~/.cursor/rules" },
      hooks: { path: "~/.cursor/hooks" },
      mcp: { path: "~/.cursor" },
    },
    project: {
      skills: { path: ".cursor/skills" },
      agents: { path: ".cursor/agents" },
      rules: { path: ".cursor/rules" },
      hooks: { path: ".cursor/hooks" },
      mcp: { path: ".cursor" },
    },
  },
  {
    id: "claude",
    label: "Claude Code",
    global: {
      skills: { path: "~/.claude/skills" },
      agents: { path: "~/.claude/agents" },
      commands: { path: "~/.claude/commands" },
      hooks: { path: "~/.claude/hooks" },
      mcp: { path: "~/.claude" },
    },
    project: {
      skills: { path: ".claude/skills" },
      agents: { path: ".claude/agents" },
      commands: { path: ".claude/commands" },
      hooks: { path: ".claude/hooks" },
      mcp: { path: ".claude" },
    },
  },
  {
    id: "opencode",
    label: "OpenCode",
    global: {
      skills: { path: "~/.config/opencode/skills" },
      agents: { path: "~/.config/opencode/agents" },
      commands: { path: "~/.config/opencode/commands" },
      hooks: { path: "~/.config/opencode/hooks" },
      mcp: { path: "~/.config/opencode" },
    },
    project: {
      skills: { path: ".opencode/skills" },
      agents: { path: ".opencode/agents" },
      commands: { path: ".opencode/commands" },
      hooks: { path: ".opencode/hooks" },
      mcp: { path: ".opencode" },
    },
  },
  {
    id: "copilot",
    label: "GitHub Copilot",
    global: {
      skills: { path: "~/.copilot/skills" },
      agents: { path: "~/.copilot/agents", agentExtension: ".agent.md" },
      mcp: { path: "~/.copilot" },
    },
    project: {
      skills: { path: ".github/skills" },
      agents: { path: ".github/agents", agentExtension: ".agent.md" },
      mcp: { path: ".github" },
    },
  },
  {
    id: "codex",
    label: "Codex",
    global: {
      skills: { path: "~/.codex/skills" },
      agents: { path: "~/.codex/agents" },
    },
    project: {
      skills: { path: ".codex/skills" },
      agents: { path: ".codex/agents" },
    },
  },
  {
    id: "agents",
    label: "Agent Skills (cross-platform)",
    global: {
      skills: { path: "~/.agents/skills" },
      agents: { path: "~/.agents/agents" },
    },
    project: {
      skills: { path: ".agents/skills" },
      agents: { path: ".agents/agents" },
    },
  },
];

export function getPlatform(id: PlatformId): PlatformDefinition {
  const platform = PLATFORMS.find((entry) => entry.id === id);
  if (!platform) {
    throw new Error(`Unknown platform: ${id}`);
  }

  return platform;
}

export function parsePlatformIds(value: string): PlatformId[] {
  if (value === "all") {
    return [...PLATFORM_IDS];
  }

  const ids = value.split(",").map((part) => part.trim()).filter(Boolean);
  const unknown = ids.filter(
    (id): id is string => !PLATFORM_IDS.includes(id as PlatformId),
  );

  if (unknown.length > 0) {
    throw new Error(
      `Unknown platform(s): ${unknown.join(", ")}. Valid: ${PLATFORM_IDS.join(", ")}, all`,
    );
  }

  return ids as PlatformId[];
}
