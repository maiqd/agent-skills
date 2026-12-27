import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, utimesSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, test } from "node:test";
import { fileURLToPath } from "node:url";

const HOOK = fileURLToPath(new URL("./readme-review.mjs", import.meta.url));
let dir, repo;

const git = (...args) =>
  execFileSync("git", ["-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", ...args], { stdio: "pipe" });
const run = (hook_event_name, extra = {}) =>
  execFileSync("node", [HOOK], {
    input: JSON.stringify({ session_id: "s1", cwd: repo, hook_event_name, ...extra }),
    env: { ...process.env, TMPDIR: dir, TEMP: dir },
    encoding: "utf8",
  });
const write = (file, text = String(Math.random())) => writeFileSync(join(repo, file), text);
const commit = () => { git("add", "-A"); git("commit", "-qm", "work"); };

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "hook-test-"));
  repo = join(dir, "repo");
  mkdirSync(repo);
  git("init", "-q", "-b", "main");
  write("old.js");
  commit();
  // Files from before the session.
  utimesSync(join(repo, "old.js"), 1, 1);
});
afterEach(() => rmSync(dir, { recursive: true, force: true }));

test("asks once after code was edited, and again after the next edit", () => {
  run("SessionStart");
  write("a b.js");
  assert.match(run("Stop"), /a b\.js.*learning-readme/s);
  assert.equal(run("Stop", { stop_hook_active: true }), "");
  assert.equal(run("Stop"), "");
  write("old.js");
  assert.match(run("Stop"), /old\.js/);
});

test("asks when the edit was committed in the same turn", () => {
  run("SessionStart");
  write("new.js");
  commit();
  assert.match(run("Stop"), /new\.js/);
});

test("does not ask again when reviewed code is committed later", () => {
  run("SessionStart");
  write("new.js");
  run("Stop");
  commit();
  assert.equal(run("Stop"), "");
});

test("stays quiet for old changes, docs, a branch switch and a question", () => {
  git("switch", "-qc", "other");
  write("theirs.js");
  commit();
  git("switch", "-q", "main");
  write("before.js");
  utimesSync(join(repo, "before.js"), 1, 1);
  // The commit on "other" must be older than the session, to the second.
  execFileSync("sleep", ["1.1"]);
  run("SessionStart");
  assert.equal(run("Stop"), "");
  write("README.md");
  git("switch", "-q", "other");
  assert.equal(run("Stop"), "");
});

test("a second SessionStart keeps edits that wait for a review", () => {
  run("SessionStart");
  write("new.js");
  run("SessionStart", { source: "compact" });
  assert.match(run("Stop"), /new\.js/);
});

test("asks after a pull request is opened, and not twice", () => {
  run("SessionStart");
  write("new.js");
  const bash = (command, stdout) => run("PostToolUse", { tool_name: "Bash", tool_input: { command }, tool_response: { stdout } });
  assert.equal(bash("gh pr view 1", "https://github.com/o/r/pull/1"), "");
  assert.equal(bash("gh pr create --dry-run", "Would have created"), "");
  assert.match(bash("git push && gh pr create --fill", "https://github.com/o/r/pull/1"), /pull request.*learning-readme/s);
  assert.equal(run("Stop"), "");
  assert.match(run("PostToolUse", { tool_name: "mcp__github__create_pull_request" }), /learning-readme/);
});

test("stays quiet outside a git repo", () => {
  run("SessionStart");
  assert.equal(run("Stop", { cwd: dir }), "");
});
