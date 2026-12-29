"""Constrain publication to explicit branch requests and small, reviewable changes."""

import unittest
from unittest.mock import call, patch

from tools.publisher import IDENTITY, parse_request, publish, validate_changes

TREE = "ab12" * 10
OLD = "a" * 40
NEW = "b" * 40


class PublisherTests(unittest.TestCase):
    def test_request_keeps_the_exact_tree_and_slug(self) -> None:
        for slug in ("fix-v2", "a" * 72):
            self.assertEqual(parse_request(f"propose/{TREE}/{slug}"), (TREE, slug))

    def test_rejects_malformed_requests(self) -> None:
        for ref in (
            "main",
            f"other/{TREE}/review",
            f"propose/{TREE[:-1]}/review",
            f"propose/{TREE.upper()}/review",
            f"propose/{TREE}/a/b",
            f"propose/{TREE}/short",
            f"propose/{TREE}/" + "a" * 73,
            f"propose/{TREE}/fix--dates",
            f"propose/{TREE}/review\n",
        ):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                parse_request(ref)

    def test_only_changed_paths_are_checked_and_returned_in_order(self) -> None:
        before = {"tools/publisher.py": OLD, "README.md": OLD}
        paths = [
            "tests/test_dates.py",
            "me/model.py",
            "examples/household/tasks.md",
            "examples/household/work/tasks.md",
            "docs/format.md",
            "README.md",
        ]
        after = {**before, **dict.fromkeys(paths, NEW)}
        self.assertEqual(validate_changes(before, after), sorted(paths))

    def test_rejects_the_entire_request_if_one_file_is_out_of_scope(self) -> None:
        for path in (
            ".github/workflows/ci.yml",
            "tools/publisher.py",
            "tests/test_publisher.py",
            "tests/test_public.py",
            "pyproject.toml",
            "docs/../README.md",
            "examples/household/../private.md",
            "me/notes.md",
        ):
            with self.subTest(path=path), self.assertRaises(ValueError):
                validate_changes({path: OLD}, {path: NEW, "README.md": NEW})

    def test_change_limit_excludes_unchanged_files_and_forbids_deletions(self) -> None:
        before = {"README.md": OLD}
        additions = {f"docs/page_{n}.md": NEW for n in range(12)}
        self.assertEqual(validate_changes(before, before | additions), sorted(additions))
        for after in (before, additions, additions | {"README.md": NEW}):
            with self.subTest(files=len(after)), self.assertRaises(ValueError):
                validate_changes(before, after)

    def test_publishes_only_the_validated_tree_and_uses_noreply_for_both_roles(self) -> None:
        ref = f"propose/{TREE}/fix-export"
        head = {"object": {"sha": OLD}}
        with (
            patch("tools.publisher.git", return_value=OLD),
            patch("tools.publisher.verify_tree") as check,
            patch("tools.publisher.api") as api,
        ):
            api.side_effect = [
                head,
                head,
                {"tree": {"sha": TREE}, "sha": NEW, "author": IDENTITY, "committer": IDENTITY},
                {},
            ]
            publish(ref, OLD)
            check.assert_called_once_with(TREE)
            self.assertEqual(IDENTITY["email"], "23325888+slawton3@users.noreply.github.com")
            self.assertEqual(
                api.call_args_list,
                [
                    call(f"ref/heads/{ref}"),
                    call("ref/heads/main"),
                    call(
                        "commits",
                        "POST",
                        tree=TREE,
                        parents=[OLD],
                        message="Fix export",
                        author=IDENTITY,
                        committer=IDENTITY,
                    ),
                    call(f"refs/heads/{ref}", "PATCH", sha=NEW, force=False),
                ],
            )

    def test_moved_base_or_incorrect_email_never_advances_a_branch(self) -> None:
        head = {"object": {"sha": OLD}}
        moved = {"object": {"sha": NEW}}
        invalid = {"email": "unexpected@example.invalid"}
        commit = {"tree": {"sha": TREE}, "author": IDENTITY, "committer": invalid, "sha": NEW}
        for responses in ([moved], [head, moved], [head, head, commit]):
            with (
                self.subTest(responses=len(responses)),
                patch("tools.publisher.git", return_value=OLD),
                patch("tools.publisher.verify_tree"),
                patch("tools.publisher.api", side_effect=responses) as api,
                self.assertRaises(ValueError),
            ):
                publish(f"propose/{TREE}/fix-export", OLD)
            self.assertFalse(any("PATCH" in c.args for c in api.call_args_list))
