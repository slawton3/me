"""Keep the copyable JSON example in sync with real reviews."""

import inspect
import json
import unittest
from datetime import date
from pathlib import Path

from me.model import make_review
from me.notebook import load
from me.render import render_json

ROOT = Path(__file__).resolve().parents[1]
TODAY = date(2030, 4, 15)


def group_counts(snapshot: str) -> dict[str, int]:
    report = json.loads(snapshot)
    version = report.get("version") if isinstance(report, dict) else None
    if type(version) is not int or version != 1:
        raise ValueError("Expected a version 1 review")
    counts = {}
    for group in ("overdue", "upcoming", "waiting", "undated"):
        tasks = report.get(group)
        if not isinstance(tasks, list):
            raise ValueError(f"Expected an array for {group}")
        counts[group] = len(tasks)
    return counts


class JsonConsumerTests(unittest.TestCase):
    def test_documented_function_matches_tested_code(self) -> None:
        guide = (ROOT / "docs/format.md").read_text(encoding="utf-8")
        self.assertIn(inspect.getsource(group_counts), guide)

    def test_empty_review(self) -> None:
        snapshot = render_json(make_review([], TODAY, 7))
        self.assertEqual(
            group_counts(snapshot), {"overdue": 0, "upcoming": 0, "waiting": 0, "undated": 0}
        )

    def test_busy_week_ignores_extra_fields(self) -> None:
        notebook = load(ROOT / "examples/household")
        self.assertFalse(notebook.problems)
        report = json.loads(render_json(make_review(notebook.items, TODAY, 7)))
        report["notes"] = ["extra"]
        report["upcoming"][0]["priority"] = 1
        self.assertEqual(
            group_counts(json.dumps(report)),
            {"overdue": 1, "upcoming": 4, "waiting": 1, "undated": 1},
        )

    def test_version_must_be_integer_one(self) -> None:
        for version in (2, "1", True, 1.0, None):
            with self.subTest(version=version), self.assertRaisesRegex(ValueError, "version"):
                group_counts(json.dumps({"version": version}))

    def test_missing_or_malformed_group_is_not_an_empty_list(self) -> None:
        for snapshot in ('{"version": 1}', '{"version": 1, "overdue": ""}'):
            with self.subTest(snapshot=snapshot), self.assertRaisesRegex(ValueError, "overdue"):
                group_counts(snapshot)
