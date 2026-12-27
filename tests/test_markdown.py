import unittest
from datetime import date

from me.markdown import parse
from me.model import Item


class MarkdownTests(unittest.TestCase):
    def test_nested_checklists_and_closed_tasks(self) -> None:
        text = """# Kitchen
- [X] Archive @due(invalid)
+ [x] Keep receipt
  * [ ] @waiting Order café chairs @due(2028-02-29)
- [ ] Email hello@example.test
"""
        tasks, problems = parse(text, "room.md")
        self.assertFalse(problems)
        self.assertEqual(
            tasks,
            [
                Item("Order café chairs", "room.md", 4, date(2028, 2, 29), waiting=True),
                Item("Email hello@example.test", "room.md", 5),
            ],
        )

    def test_fenced_samples_do_not_create_tasks(self) -> None:
        for marker in ("~~~~", "````"):
            text = f"{marker}md\n{marker[:3]}\n- [ ] hidden\n{marker}\n- [ ] visible"
            self.assertEqual(parse(text, "a.md"), ([Item("visible", "a.md", 5)], []))

    def test_unclosed_fence_is_actionable(self) -> None:
        _, errors = parse("Intro\n~~~\n- [ ] hidden", "a.md")
        self.assertEqual(errors[0].line, 2)

    def test_rejects_invalid_metadata_without_leaking_values(self) -> None:
        for body in (
            "",
            "@waiting",
            "@due(2028-02-29)",
            "A @waiting @waiting",
            "A @due(2027-02-29)",
            "A @due(20280229)",
            "A @due(2028-W09-2)",
            "A @due(2028-01-01) @due(2029-01-01)",
            "A @Due(2028-01-03)",
            "A @due tomorrow",
            "A \x1b[2J",
        ):
            with self.subTest(body=body):
                tasks, errors = parse(f"- [ ] {body}", "a.md")
                self.assertEqual(tasks, [])
                self.assertEqual(len(errors), 1)
                self.assertNotIn("2028", errors[0].message)
