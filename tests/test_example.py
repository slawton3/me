"""Exercise the documented invocation from outside the Python process."""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ExampleTests(unittest.TestCase):
    def test_readme_includes_the_actual_review(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "me", "review", "examples/household", "--as-of", "2030-04-15"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        self.assertIn("Overdue (1)", result.stdout)
        self.assertIn("Due in window (4)", result.stdout)
        self.assertNotIn("watering schedule", result.stdout)
        self.assertIn(result.stdout, (ROOT / "README.md").read_text(encoding="utf8"))
