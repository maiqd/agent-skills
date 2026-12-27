// Claude Code hook: asks Claude to apply the learning-readme skill when coding is done or a pull request is opened.
// Run by hooks.json, with the event as JSON on stdin. It only reads the repo, and never blocks Claude if it fails.
//
// SessionStart  remembers the time.
// Stop          asks for a review if code was edited since that time, then moves the time forward.
// PostToolUse   asks for a review of the whole pull request that was just opened.
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const SKILL = "agent-skills:learning-readme";
// Editing only these is not coding.
const NOT_CODE =
  /\.(md|mdx|txt|rst|png|jpe?g|gif|webp|svg|log)$|(^|\/)(\.DS_Store|\.idea\/.*|\.vscode\/.*|package-lock\.json|yarn\.lock|pnpm-lock\.yaml)$/i;

const git = (cwd, ...args) =>
  execFileSync("git", ["-C", cwd, ...args], {
    encoding: "utf8",
    maxBuffer: 64 * 1024 * 1024,
    stdio: ["ignore", "pipe", "ignore"],
  });

// Files must be both uncommitted or committed here, and written since then. A pull or a branch switch writes files
// too, but leaves them clean and makes no local commit, so it does not count.
// shortcut: misses deleted files and repos other than the current folder's, add them if reviews get skipped.
function editedCode(cwd, since) {
  const root = git(cwd, "rev-parse", "--show-toplevel").trim();
  const uncommitted = git(root, "status", "--porcelain", "-z", "--untracked-files=all", "--no-renames")
    .split("\0")
    .map((entry) => entry.slice(3));
  let committed = [];
  try {
    committed = git(
      root, "log", "-g", "-z", "--grep-reflog=^commit", `--since=${new Date(since).toISOString()}`, "--name-only", "--format=",
    ).split("\0");
  } catch {
    // A new repo has no commits yet.
  }
  return [...new Set([...uncommitted, ...committed].map((path) => path.trim()))].filter((path) => {
    const file = join(root, path);
    return path && !NOT_CODE.test(path) && existsSync(file) && statSync(file).mtimeMs >= since;
  });
}

const openedPullRequest = ({ tool_name: tool, tool_input: input, tool_response: response }) =>
  tool.endsWith("create_pull_request") ||
  (/\bgh pr create\b/.test(input?.command ?? "") && /\/pull\/\d+/.test(JSON.stringify(response ?? "")));

function main() {
  const event = JSON.parse(readFileSync(0, "utf8"));
  const name = event.hook_event_name;
  const stateFile = join(tmpdir(), `readme-review-${event.session_id.replace(/[^\w-]/g, "")}`);
  const remember = () => writeFileSync(stateFile, String(Date.now()));
  const say = (additionalContext) =>
    console.log(JSON.stringify({ hookSpecificOutput: { hookEventName: name, additionalContext } }));

  if (name === "SessionStart") {
    // It also runs after a resume or a compaction, when earlier edits may still wait for their review.
    if (!existsSync(stateFile)) remember();
    return;
  }

  if (name === "PostToolUse") {
    if (!openedPullRequest(event)) return;
    remember();
    say(
      `A pull request was just opened. Use the ${SKILL} skill now to review the README against the whole pull request, and fix what is missing.`,
    );
    return;
  }

  // Claude is finishing the review this hook asked for, or the session started before the hook was installed.
  if (event.stop_hook_active || !existsSync(stateFile)) return remember();

  const files = editedCode(event.cwd, Number(readFileSync(stateFile, "utf8")));
  if (files.length === 0) return;
  remember();
  const shown = files.slice(0, 10).join(", ") + (files.length > 10 ? ` and ${files.length - 10} more` : "");
  say(
    `Code changed in this turn: ${shown}. If the work is done, use the ${SKILL} skill to review the README against it, and fix what is missing. ` +
      "If you are waiting for the user or the work is unfinished, leave the README for now. Your final message must start with the result of the work itself, because the user may read only that one.",
  );
}

try {
  main();
} catch {
  // Not a git repo, or git is missing: there is nothing to review.
}
