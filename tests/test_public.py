"""Exercise the publication guard with synthetic, isolated Git indexes."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_GUARD = Path(__file__).resolve().parents[1] / "tools" / "check_public.py"


class PublicIndexTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "--quiet")

    def git(self, *args: str) -> None:
        subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True)

    def stage(self, name: str, data: bytes) -> Path:
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.git("add", "--", name)
        return path

    def check(self, expected: int, directory: Path | None = None) -> str:
        result = subprocess.run(
            [sys.executable, str(_GUARD)],
            cwd=directory or self.repo,
            env=self.env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        self.assertEqual(result.stdout, "")
        return result.stderr

    def test_checks_staged_bytes_including_outside_current_directory(self) -> None:
        task = self.stage("examples/household/work/tasks.md", b"- [ ] Get stamps")
        path = self.stage("README.md", b"ghp_" + b"q" * 36)
        path.write_bytes(b"Ready")
        error = self.check(1, task.parent)
        self.assertIn("access token", error)
        self.assertNotIn("qqq", error)
        self.git("add", "README.md")
        path.write_bytes(b"ghp_" + b"q" * 36)
        self.assertEqual(self.check(0), "")

    def test_rejects_unapproved_paths_without_logging_names(self) -> None:
        self.stage("examples/household/credentials.md", b"")
        self.stage("docs/personal statement.pdf", b"")
        error = self.check(1)
        self.assertEqual(error.count("unapproved path"), 2)
        self.assertNotIn("credentials", error)
        self.assertNotIn("statement", error)

    @unittest.skipIf(os.name == "nt", "Windows symlink privileges vary")
    def test_rejects_symlink_even_when_target_is_absent(self) -> None:
        (self.repo / "README.md").symlink_to("missing")
        self.git("add", "README.md")
        self.assertIn("non-regular", self.check(1))

    def test_rejects_binary_and_sensitive_content_without_echoing(self) -> None:
        for label, data in (
            ("non-text", b"\0"),
            ("invalid UTF-8", b"\xff"),
            ("home directory", b"/Users" + b"/example"),
            ("home directory", b"C:\\Users" + b"\\example"),
            ("personal identifier", b"000-00-" + b"0000"),
            ("private key", b"-----BEGIN " + b"OPENSSH PRIVATE KEY-----"),
        ):
            with self.subTest(label=label):
                self.stage("README.md", b"do-not-log " + data)
                error = self.check(1)
                self.assertIn(label, error)
                self.assertNotIn("do-not-log", error)

    def test_cannot_pass_without_an_index(self) -> None:
        self.assertIn("empty index", self.check(1))
