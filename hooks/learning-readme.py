#!/usr/bin/env python3
"""Asks the agent to use the learning-readme skill when it has finished coding, or has opened a pull request.

Run by the agent's own program, never by hand: hooks.json for Claude Code, hooks-cursor.json for Cursor.
In a project that has docs/build-log.md it also asks for the app-case-study skill.
The README explains the flow. The first argument says what happened:

  start          A session started. Remembers which files were already changed, so that old work is not asked about.
  pull-request   A shell command or a GitHub tool ran. Speaks up only if it opened a pull request.
  stop           The agent wants to end its turn. Speaks up only if code changed since the last time.

It only reads the repository, and keeps its notes outside it. To turn it off in one repository:
git config learning-readme.hook false
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

STOP_MESSAGE = """\
Code changed since the last README check: {files}.

If the coding is finished, use the learning-readme skill now, section "After a change", or "Write it from the start" \
if the README is missing or only says how to run the project. Check that the README still explains how the project \
works and why, and fix what is wrong or missing. If nothing there needs to change, say so in one line. If the project \
has neither CLAUDE.md nor AGENTS.md, add a short CLAUDE.md.

If you are not finished, for example because you are waiting for an answer, just stop. Commit or push only if the user \
already asked for that.

The user may read only your last message. So start it with the result of the work itself, even if you already gave \
that, and put the README after it."""

PULL_REQUEST_MESSAGE = """\
You opened a pull request. Now use the learning-readme skill, section "Review a pull request", or "Write it from the \
start" if the README is missing or only says how to run the project. Read the full diff against the base branch, check \
that the README explains what is new and why, and fix the gaps on the same branch. If the project has neither CLAUDE.md \
nor AGENTS.md, add a short CLAUDE.md. If the user told you to leave the README alone, skip this.

The user may read only your last message. So start it with the pull request and what it does, and put the README after \
it."""

# Added to both messages when a project keeps a build log. The file is the switch, so other projects never see this.
BUILD_LOG = "docs/build-log.md"
BUILD_LOG_MESSAGE = """

This project keeps a build log: {logs}. If a design decision was made, reversed or measured, or something broke, also \
use the app-case-study skill, section "Add an entry". If nothing like that happened, leave the log alone."""

# Changing these does not count as coding.
DOCUMENTS = {".md", ".mdx", ".markdown", ".rst", ".txt", ".adoc", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf"}
LOCK_FILES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "packages.lock.json", "poetry.lock",
              "uv.lock", "Cargo.lock", "Gemfile.lock", "composer.lock", "go.sum", "LICENSE"}
MOST_FILES = 500
KEEP_NOTES_FOR = 30 * 24 * 60 * 60

# "gh" where a command can start, with any settings and options in front of the subcommand.
GH = r"(?:^|[;&|(\n])\s*(?:\w+=\S*\s+)*gh\s+(?:(?:-R|--repo)[\s=]\S+\s+)?"


def git(repo, *arguments):
    """Returns what git printed, or None if it failed."""
    try:
        run = subprocess.run(["git", "-C", str(repo), *arguments], capture_output=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return run.stdout.decode("utf-8", "surrogateescape") if run.returncode == 0 else None


def repositories(event):
    """The repositories the agent may be working in."""
    folders = [event.get("cwd"), os.environ.get("CLAUDE_PROJECT_DIR"), *(event.get("workspace_roots") or [])]
    found = []
    for folder in filter(None, folders):
        root = git(folder, "rev-parse", "--show-toplevel")
        if root:
            found.append(root.strip())
        elif os.path.isdir(folder):
            # A cloud session with several repositories starts in the folder above them.
            found += [str(child) for child in sorted(Path(folder).iterdir()) if (child / ".git").exists()]
    return [repo for repo in dict.fromkeys(found)
            if (git(repo, "config", "--type=bool", "learning-readme.hook") or "").strip() != "false"]


def is_code(path):
    name = os.path.basename(path)
    return name not in LOCK_FILES and os.path.splitext(name)[1].lower() not in DOCUMENTS


def fingerprint(repo, path):
    file = os.path.join(repo, path)
    if os.path.islink(file):
        return "link " + os.readlink(file)
    if not os.path.exists(file):
        return "deleted"
    if os.path.isdir(file):
        return None  # a submodule
    with open(file, "rb") as content:
        return hashlib.sha1(content.read()).hexdigest()


def work(repo, since):
    """The code files that this session may have changed, each with a fingerprint of its content.

    Uncommitted files count, and so do this user's commits since the session started. Contents are compared, so
    committing, amending or switching branches does not look like new work, and neither does pulling other people's.
    """
    names = git(repo, "diff", "--name-only", "--no-renames", "-z", "HEAD")
    if names is None:  # no commit yet
        names = git(repo, "ls-files", "-z") or ""
    names += git(repo, "ls-files", "--others", "--exclude-standard", "-z") or ""
    committer = re.search(r"<(.+)>", git(repo, "var", "GIT_COMMITTER_IDENT") or "")
    if committer:
        names += git(repo, "log", "--since=" + since, "--fixed-strings", "--committer=<" + committer.group(1) + ">",
                     "--no-renames", "--name-only", "--format=", "-z", "HEAD") or ""

    paths = sorted({name.strip("\n") for name in names.split("\0")} - {""})
    prints = {path: fingerprint(repo, path) for path in list(filter(is_code, paths))[:MOST_FILES]}
    return {path: value for path, value in prints.items() if value}


class Notes:
    """What this script remembers about one session, in a small file outside the repository."""

    def __init__(self, session):
        folder = os.environ.get("CLAUDE_PLUGIN_DATA")
        self.folder = Path(folder) if folder else Path.home() / ".cache" / "agent-skills"
        self.file = self.folder / ("learning-readme-" + hashlib.sha1(session.encode()).hexdigest() + ".json")
        try:
            saved = json.loads(self.file.read_text())
        except (OSError, ValueError):
            saved = {}
        self.is_new = not saved
        self.started = saved.get("started") or time.strftime("%Y-%m-%dT%H:%M:%S%z")
        self.seen = saved.get("seen") or {}
        self.reviewing = saved.get("reviewing", False)

    def save(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        content = {"started": self.started, "seen": self.seen, "reviewing": self.reviewing}
        self.file.write_text(json.dumps(content))

    def delete_old(self):
        for file in self.folder.glob("learning-readme-*.json"):
            if time.time() - file.stat().st_mtime > KEEP_NOTES_FOR:
                file.unlink()

    def see(self, repo):
        """Notes the current work, and returns the files that were not seen in this state before."""
        before = self.seen.get(repo, {})
        now = work(repo, self.started)
        self.seen[repo] = {**before, **now}
        return [path for path, value in now.items() if before.get(path) != value]


def opens_pull_request(event):
    tool = event.get("tool_name") or ""
    if tool.endswith("create_pull_request"):
        return True
    command = (event.get("tool_input") or {}).get("command") or ""
    command = command.replace("\\\n", " ")
    if re.search(GH + r"pr\s+create\b(?![^\n;&|]*\s(?:--help|-h|--dry-run)\b)", command):
        return True
    call = re.search(GH + r"api\s[^\n]*?/pulls[\"']?(?=\s|$)(.*)", command, re.DOTALL)
    return bool(call
                and re.search(r"\bhead=|\s--input\b", call.group(1))
                and not re.search(r"(?:-X|--method)[\s=]*GET\b", call.group(0)))


def is_waiting(event):
    """True when the turn ends but the work goes on, or never started."""
    helpers = [task for task in event.get("background_tasks") or [] if task.get("type") in ("subagent", "workflow")]
    return bool(helpers) or event.get("permission_mode") == "plan" or event.get("status") in ("aborted", "error")


def about_build_logs(repos):
    logs = [os.path.join(repo, BUILD_LOG) for repo in repos if os.path.isfile(os.path.join(repo, BUILD_LOG))]
    return BUILD_LOG_MESSAGE.format(logs=", ".join(logs)) if logs else ""


def context_for_claude(event_name, message):
    return {"hookSpecificOutput": {"hookEventName": event_name, "additionalContext": message}}


def main():
    happened = sys.argv[1]
    event = json.load(sys.stdin)
    in_cursor = "conversation_id" in event
    if happened == "pull-request" and not opens_pull_request(event):
        return None
    if happened == "stop" and is_waiting(event):
        return None

    notes = Notes(event.get("session_id") or event.get("conversation_id") or "")
    if happened == "start" and not notes.is_new:
        return None  # resumed or compacted: what was noted before still holds

    changes = {repo: notes.see(repo) for repo in repositories(event)}
    changed = [path for paths in changes.values() for path in paths]
    answer = None
    if happened == "start":
        notes.delete_old()
    elif happened == "pull-request":
        notes.reviewing = True
        message = PULL_REQUEST_MESSAGE + about_build_logs(changes)
        answer = {"additional_context": message} if in_cursor else context_for_claude("PostToolUse", message)
    else:
        # The turn that this script asked for ends here. Asking again would never stop.
        asked_already = event.get("stop_hook_active") or event.get("loop_count") or notes.reviewing
        notes.reviewing = False
        if changed and not asked_already:
            files = ", ".join(changed[:8]) + (" and {} more".format(len(changed) - 8) if len(changed) > 8 else "")
            message = STOP_MESSAGE.format(files=files) + about_build_logs(repo for repo in changes if changes[repo])
            answer = {"followup_message": message} if in_cursor else context_for_claude("Stop", message)
    notes.save()
    return answer


if __name__ == "__main__":
    try:
        result = main()
        if result:
            print(json.dumps(result))
    except Exception as problem:  # a README reminder must never get in the way of the work
        print("learning-readme hook: {!r}".format(problem), file=sys.stderr)
