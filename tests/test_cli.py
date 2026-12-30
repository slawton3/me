import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from me.cli import main


class CliTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tasks = self.root / "tasks.md"

    def run_cli(
        self, command: str, *options: str, folder: Path | None = None
    ) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            result = main([command, str(folder or self.root), *options])
        return result, out.getvalue(), err.getvalue()

    def test_invalid_data_never_produces_a_partial_report(self) -> None:
        self.tasks.write_text(
            "- [ ] private\n- [ ] private @due(yesterday)\n- [ ]", encoding="utf8"
        )
        for command in ("check", "review"):
            status, out, err = self.run_cli(command)
            self.assertEqual((status, out), (1, ""))
            self.assertIn("tasks.md:2:", err)
            self.assertIn("tasks.md:3:", err)
            self.assertNotIn("private", err)

    def test_json_contract_and_no_changes_to_sources(self) -> None:
        sub = self.root / "garden"
        sub.mkdir()
        path = sub / "beds.MD"
        data = b"\xef\xbb\xbf- [ ] Plant peas @due(2030-03-20)\r\n"
        path.write_bytes(data)
        status, out, err = self.run_cli("review", "--as-of", "2030-03-20", "--format", "json")
        self.assertEqual((status, err), (0, ""))
        self.assertEqual(
            json.loads(out),
            {
                "version": 1,
                "as_of": "2030-03-20",
                "through": "2030-03-26",
                "overdue": [],
                "waiting": [],
                "undated": [],
                "upcoming": [
                    {
                        "source": "garden/beds.MD",
                        "line": 1,
                        "title": "Plant peas",
                        "due": "2030-03-20",
                        "waiting": False,
                    }
                ],
            },
        )
        self.assertEqual(path.read_bytes(), data)
        self.assertEqual(list(sub.iterdir()), [path])

    def test_init_requires_a_new_folder_and_protects_existing_content(self) -> None:
        folder = self.root / "new"
        self.assertEqual(self.run_cli("init", folder=folder)[0], 0)
        self.assertEqual(self.run_cli("check", folder=folder)[0], 0)
        task = folder / "tasks.md"
        task.write_text("Keep me", encoding="utf8")
        self.assertEqual(self.run_cli("init", folder=folder)[0], 2)
        self.assertEqual(task.read_text(encoding="utf8"), "Keep me")

    def test_init_refuses_git_worktrees(self) -> None:
        (self.root / ".git").touch()
        new = self.root / "private"
        self.assertEqual(self.run_cli("init", folder=new)[0], 2)
        self.assertFalse(new.exists())

    def test_hidden_files_and_other_formats_are_ignored(self) -> None:
        hidden = self.root / ".archive"
        hidden.mkdir()
        for path in [hidden / "old.md", self.root / ".notes.md", self.root / "other.txt"]:
            path.write_text("- [ ] bad @due", encoding="utf8")
        self.assertEqual(self.run_cli("check")[0], 2)
        self.tasks.write_bytes(b"\xfe")
        self.assertEqual(self.run_cli("check")[0], 1)
        self.tasks.write_text("- [ ] Task", encoding="utf8")
        self.assertEqual(self.run_cli("check")[0], 0)

    @unittest.skipIf(os.name == "nt", "Windows symlink privileges vary")
    def test_links_are_skipped_and_linked_roots_rejected(self) -> None:
        sub = self.root / "notes"
        sub.mkdir()
        (sub / "real.md").touch()
        self.tasks.write_text("- [ ] hidden @due", encoding="utf8")
        (sub / "link.md").symlink_to(self.tasks)
        (sub / "loop").symlink_to(self.root, target_is_directory=True)
        self.assertEqual(self.run_cli("check", folder=sub)[0], 0)
        self.assertEqual(self.run_cli("check", folder=sub / "loop")[0], 2)

    def test_bad_dates_and_days_are_usage_errors(self) -> None:
        self.tasks.touch()
        for flag, value in [("--as-of", "2030-02-30"), ("--days", "0")]:
            self.assertEqual(self.run_cli("review", flag, value)[0], 2)

    def test_strict_check_locates_missed_tasks_without_echoing_content(self) -> None:
        data = b"# Plan\n  * [ ]Call\n+ [ ] Confirm @du(2030-05-03)\n"
        self.tasks.write_bytes(data)

        self.assertEqual(self.run_cli("check")[0], 0)
        status, out, err = self.run_cli("review", "--as-of", "2030-05-03")
        self.assertEqual((status, err), (0, ""))
        self.assertNotIn("Call", out)
        self.assertIn("Undated (1)", out)
        self.assertIn("Confirm @du(2030-05-03)", out)

        status, out, err = self.run_cli("check", "--strict")
        self.assertEqual((status, out), (1, ""))
        self.assertEqual(
            err.splitlines(),
            [
                "tasks.md:2: add a space after [ ]",
                "tasks.md:3: use @due(YYYY-MM-DD) instead of @du(...)",
            ],
        )
        self.assertEqual(self.tasks.read_bytes(), data)

    def test_strict_check_ignores_prose_examples_and_closed_tasks(self) -> None:
        self.tasks.write_text(
            """Example: - [ ]Call @du(2030-05-03)
~~~
- [ ]Call
- [ ] Confirm @du(2030-05-03)
~~~
- [x] Old @du(2030-05-03)
- [X]Done
- [ ] Email team@du.example @due(2030-05-03)
- [ ] Read about @du and @dust
""",
            encoding="utf8",
        )
        status, out, err = self.run_cli("check", "--strict")
        self.assertEqual((status, err), (0, ""))
        self.assertIn("2 open tasks", out)
