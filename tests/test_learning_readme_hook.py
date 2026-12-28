"""Runs hooks/learning-readme.py the way an agent does: JSON on standard input, in a real Git repository.

Run with: npm test
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "hooks" / "learning-readme.py"
OPENED = {"tool_name": "Bash", "tool_input": {"command": "gh pr create --title 'Add login' --body 'See the README'"}}


class LearningReadmeHook(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(os.path.realpath(temporary.name))
        self.repo = self.new_repo("project")

    # Helpers

    def new_repo(self, name):
        repo = self.folder / name
        repo.mkdir()
        self.git("init", "-q", "-b", "main", repo=repo)
        self.git("config", "user.name", "Agent", repo=repo)
        self.git("config", "user.email", "agent@example.com", repo=repo)
        self.git("config", "commit.gpgsign", "false", repo=repo)
        self.write("app.py", "print(1)", repo=repo)
        self.write("README.md", "# App", repo=repo)
        self.commit(repo=repo, when="2020-01-01T00:00:00")
        return repo

    def git(self, *arguments, repo=None, **environment):
        subprocess.run(["git", "-C", str(repo or self.repo), *arguments], check=True, capture_output=True,
                       env={**os.environ, **environment})

    def commit(self, repo=None, when=None, author="agent@example.com"):
        dates = {"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when} if when else {}
        self.git("add", "-A", repo=repo)
        self.git("commit", "-q", "-m", "Change", repo=repo, GIT_COMMITTER_EMAIL=author, **dates)

    def write(self, name, content, repo=None):
        file = (repo or self.repo) / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content)

    def run_hook(self, happened, text):
        environment = {key: value for key, value in os.environ.items() if key != "CLAUDE_PROJECT_DIR"}
        environment["CLAUDE_PLUGIN_DATA"] = str(self.folder / "notes")
        return subprocess.run([sys.executable, str(SCRIPT), happened], input=text, capture_output=True, text=True,
                              env=environment)

    def hook(self, happened, **event):
        event = {"session_id": "one", "cwd": str(self.repo), **event}
        run = self.run_hook(happened, json.dumps(event))
        self.assertEqual((run.returncode, run.stderr), (0, ""))
        return json.loads(run.stdout) if run.stdout else None

    def assert_asks_about(self, answer, *files):
        self.assertIsNotNone(answer, "the hook said nothing")
        self.assertEqual(answer["hookSpecificOutput"]["hookEventName"], "Stop")
        message = answer["hookSpecificOutput"]["additionalContext"]
        self.assertIn("learning-readme skill", message)
        self.assertIn("README check: " + ", ".join(files) + ".\n", message)

    # When coding is done

    def test_asks_once_for_each_change(self):
        self.hook("start")
        self.write("app.py", "print(2)")
        self.write("new/file.py", "print(3)")
        self.assert_asks_about(self.hook("stop"), "app.py", "new/file.py")
        self.assertIsNone(self.hook("stop"))
        self.write("app.py", "print(4)")
        self.assert_asks_about(self.hook("stop"), "app.py")

    def test_does_not_ask_again_when_the_work_is_committed(self):
        self.hook("start")
        self.write("app.py", "print(2)")
        self.hook("stop")
        self.commit()
        self.assertIsNone(self.hook("stop"))

    def test_asks_about_work_that_was_committed_before_the_turn_ended(self):
        self.hook("start")
        self.write("app.py", "print(2)")
        self.commit()
        self.assert_asks_about(self.hook("stop"), "app.py")

    def test_asks_about_a_deleted_file(self):
        self.hook("start")
        (self.repo / "app.py").unlink()
        self.assert_asks_about(self.hook("stop"), "app.py")

    def test_asks_when_the_repository_has_no_commit_yet(self):
        self.git("update-ref", "-d", "HEAD")
        self.git("rm", "-rq", "--cached", ".")
        self.write(".gitignore", "")
        self.assert_asks_about(self.hook("stop"), ".gitignore", "app.py")

    def test_asks_about_names_with_spaces_and_accents(self):
        self.hook("start")
        self.write("thư mục/tệp mới.py", "print(2)")
        self.assert_asks_about(self.hook("stop"), "thư mục/tệp mới.py")

    def test_shortens_a_long_list(self):
        self.hook("start")
        for number in range(10):
            self.write("file{}.py".format(number), "print()")
        self.assertIn("file7.py and 2 more.", self.hook("stop")["hookSpecificOutput"]["additionalContext"])

    def test_works_from_a_subfolder(self):
        self.hook("start")
        self.write("src/a.py", "print(2)")
        self.assert_asks_about(self.hook("stop", cwd=str(self.repo / "src")), "src/a.py")

    def test_works_from_the_folder_above_several_repositories(self):
        second = self.new_repo("second")
        self.hook("start", cwd=str(self.folder))
        self.write("b.py", "print(2)", repo=second)
        self.assert_asks_about(self.hook("stop", cwd=str(self.folder)), "b.py")

    # When there is nothing to ask

    def test_is_quiet_when_nothing_changed(self):
        self.hook("start")
        self.assertIsNone(self.hook("stop"))

    def test_is_quiet_about_documents_and_lock_files(self):
        self.hook("start")
        self.write("README.md", "# App, explained")
        self.write("docs/flow.png", "picture")
        self.write("package-lock.json", "{}")
        self.assertIsNone(self.hook("stop"))

    def test_is_quiet_about_changes_from_before_the_session(self):
        self.write("app.py", "print('old work')")
        self.hook("start")
        self.assertIsNone(self.hook("stop"))

    def test_is_quiet_about_other_peoples_commits(self):
        self.hook("start")
        self.write("app.py", "print('theirs')")
        self.commit(author="someone.else@example.com")
        self.assertIsNone(self.hook("stop"))

    def test_is_quiet_when_switching_to_an_older_branch(self):
        self.git("checkout", "-q", "-b", "feature")
        self.write("app.py", "print('feature')")
        self.commit(when="2021-01-01T00:00:00")
        self.git("checkout", "-q", "main")
        self.hook("start")
        self.git("checkout", "-q", "feature")
        self.assertIsNone(self.hook("stop"))

    def test_is_quiet_after_the_turn_it_asked_for(self):
        self.hook("start")
        self.write("app.py", "print(2)")
        self.hook("stop")
        self.write("app.py", "print(2)  # why")
        self.assertIsNone(self.hook("stop", stop_hook_active=True))
        self.assertIsNone(self.hook("stop"))

    def test_waits_until_helpers_are_done_and_the_plan_is_approved(self):
        self.hook("start")
        self.write("app.py", "print(2)")
        self.assertIsNone(self.hook("stop", background_tasks=[{"type": "subagent"}]))
        self.assertIsNone(self.hook("stop", permission_mode="plan"))
        self.assert_asks_about(self.hook("stop", background_tasks=[{"type": "shell"}]), "app.py")

    def test_resuming_a_session_keeps_what_was_not_asked_yet(self):
        self.hook("start")
        self.write("app.py", "print(2)")
        self.hook("start", source="compact")
        self.assert_asks_about(self.hook("stop"), "app.py")

    def test_can_be_turned_off_for_one_repository(self):
        self.hook("start")
        self.git("config", "learning-readme.hook", "false")
        self.write("app.py", "print(2)")
        self.assertIsNone(self.hook("stop"))

    def test_is_quiet_outside_a_repository(self):
        empty = self.folder / "empty"
        empty.mkdir()
        self.assertIsNone(self.hook("stop", cwd=str(empty)))

    def test_never_gets_in_the_way_when_it_fails(self):
        run = self.run_hook("stop", "not JSON")
        self.assertEqual((run.returncode, run.stdout), (0, ""))
        self.assertIn("learning-readme hook", run.stderr)

    # After a pull request opens

    def test_asks_for_a_review_and_then_stays_quiet_for_that_turn(self):
        self.hook("start")
        self.write("app.py", "print(2)")
        self.commit()
        answer = self.hook("pull-request", **OPENED)["hookSpecificOutput"]
        self.assertEqual(answer["hookEventName"], "PostToolUse")
        self.assertIn('"Review a pull request"', answer["additionalContext"])
        self.write("app.py", "print(2)  # the reason")
        self.assertIsNone(self.hook("stop"))
        self.write("app.py", "print(3)")
        self.assert_asks_about(self.hook("stop"), "app.py")

    def test_recognises_the_ways_to_open_a_pull_request(self):
        commands = [
            "gh pr create --fill",
            "git push -u origin x && gh pr create --fill",
            "GH_TOKEN=x gh -R me/app pr create \\\n  --title a \\\n  --body b",
            "gh api repos/me/app/pulls -f title=a -f head=x -f base=main",
            "gh api -X POST 'repos/me/app/pulls' --input /tmp/body.json",
            "gh api repos/me/app/pulls \\\n  -f title=a \\\n  -f head=x \\\n  -f base=main --jq .html_url",
            "N=$(gh api repos/me/app/pulls -f head=x -f base=main --jq .number)",
        ]
        for command in commands:
            with self.subTest(command):
                self.assertIsNotNone(self.hook("pull-request", tool_name="Bash", tool_input={"command": command}))
        self.assertIsNotNone(self.hook("pull-request", tool_name="mcp__github__create_pull_request", tool_input={}))

    def test_is_quiet_about_other_commands(self):
        commands = [
            "gh pr view 3",
            "gh pr create --help",
            "gh pr create --dry-run --fill",
            "gh api repos/me/app/pulls",
            "gh api -X GET repos/me/app/pulls -f head=me:x",
            "gh api repos/me/app/pulls/3/comments -f body=head=x",
            "gh api repos/me/app/pulls/3 -X PATCH -f title=a",
            "echo 'run gh pr create next'",
            "git commit -m 'gh pr create'",
        ]
        for command in commands:
            with self.subTest(command):
                self.assertIsNone(self.hook("pull-request", tool_name="Bash", tool_input={"command": command}))

    # When a project keeps a build log

    def test_asks_for_the_build_log_only_where_there_is_one(self):
        second = self.new_repo("second")
        self.write("docs/build-log.md", "# Build log", repo=second)
        self.commit(repo=second, when="2020-01-01T00:00:00")
        self.hook("start", cwd=str(self.folder))
        self.write("app.py", "print(2)")
        message = self.hook("stop", cwd=str(self.folder))["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn("app-case-study", message)
        self.write("app.py", "print(2)", repo=second)
        message = self.hook("stop", cwd=str(self.folder))["hookSpecificOutput"]["additionalContext"]
        self.assertIn("app-case-study skill", message)
        self.assertIn("keeps a build log: " + str(second / "docs/build-log.md") + ".", message)

    def test_asks_for_the_build_log_when_a_pull_request_opens(self):
        self.assertNotIn("app-case-study", self.hook("pull-request", **OPENED)["hookSpecificOutput"]["additionalContext"])
        self.write("docs/build-log.md", "# Build log")
        self.assertIn("app-case-study", self.hook("pull-request", **OPENED)["hookSpecificOutput"]["additionalContext"])

    # Cursor sends and expects other names

    def test_speaks_the_language_of_cursor(self):
        event = {"session_id": None, "cwd": None, "conversation_id": "c", "workspace_roots": [str(self.repo)]}
        self.hook("start", **event)
        self.write("app.py", "print(2)")
        self.assertIsNone(self.hook("stop", status="aborted", loop_count=0, **event))
        self.assertIn("app.py", self.hook("stop", status="completed", loop_count=0, **event)["followup_message"])
        self.write("app.py", "print(3)")
        self.assertIsNone(self.hook("stop", status="completed", loop_count=1, **event))
        answer = self.hook("pull-request", **{**event, **OPENED, "tool_name": "Shell"})
        self.assertIn("learning-readme skill", answer["additional_context"])


if __name__ == "__main__":
    unittest.main()
