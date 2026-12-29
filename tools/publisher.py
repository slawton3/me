"""Publish a reviewed tree on its request branch without checking out proposed code."""

import base64
import json
import os
import re
import subprocess
import sys
from typing import Any

REPO = "slawton3/me"
IDENTITY = {"name": "Sean Lawton", "email": "23325888+slawton3@users.noreply.github.com"}
_ALLOWED = re.compile(
    r"README\.md|docs/[a-zA-Z0-9_-]+\.md|(?:me|tests)/[a-zA-Z0-9_]+\.py|"
    r"examples/household/(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+\.md"
)
_PROTECTED = {"tests/test_public.py", "tests/test_publisher.py"}


def parse_request(ref: str) -> tuple[str, str]:
    match = re.fullmatch(r"propose/([0-9a-f]{40})/([a-z0-9]+(?:-[a-z0-9]+)*)", ref)
    if not match or not 6 <= len(match[2]) <= 72:
        raise ValueError("Invalid request branch")
    return match[1], match[2]


def validate_changes(before: dict[str, str], after: dict[str, str]) -> list[str]:
    if before.keys() - after.keys():
        raise ValueError("No deletions through the publisher")
    paths = sorted(path for path, sha in after.items() if before.get(path) != sha)
    if not 1 <= len(paths) <= 12:
        raise ValueError("Expected 1 to 12 changed files")
    if any(not _ALLOWED.fullmatch(path) or path in _PROTECTED for path in paths):
        raise ValueError("Change outside the allowed paths")
    return paths


def api(path: str, method: str = "GET", **payload: object) -> dict[str, Any]:
    args = ["gh", "api", "--method", method, f"repos/{REPO}/git/{path}"]
    if payload:
        args.extend(["--input", "-"])
    data = subprocess.check_output(args, input=json.dumps(payload).encode() if payload else None)
    response: dict[str, Any] = json.loads(data)
    return response


def tree_files(tree: str) -> dict[str, str]:
    response = api(f"trees/{tree}?recursive=1")
    if response["truncated"] or response["sha"] != tree:
        raise ValueError("Incomplete tree")
    files = {}
    for entry in response["tree"]:
        if entry["type"] == "tree":
            continue
        if entry["type"] != "blob" or entry["mode"] != "100644" or entry["size"] > 1_048_576:
            raise ValueError("Only ordinary files up to 1 MiB are supported")
        files[entry["path"]] = entry["sha"]
    return files


def git(*args: str, data: bytes | None = None) -> str:
    return subprocess.check_output(["git", *args], input=data).decode("ascii").strip()


def verify_tree(tree: str) -> None:
    """Build only the Git index. The working directory stays on trusted main."""
    before = tree_files(git("rev-parse", "HEAD^{tree}"))
    after = tree_files(tree)
    for path in validate_changes(before, after):
        sha = after[path]
        blob = api(f"blobs/{sha}")
        if blob["encoding"] != "base64":
            raise ValueError("Expected a base64 blob")
        data = base64.b64decode(blob["content"])
        if git("hash-object", "-w", "--stdin", data=data) != sha:
            raise ValueError("Incorrect blob")
        git("update-index", "--add", "--cacheinfo", "100644", sha, path)
    if git("write-tree") != tree:
        raise ValueError("Proposed content differs from the validated files")
    subprocess.run([sys.executable, "-I", "tools/check_public.py"], check=True)


def publish(ref: str, base: str) -> None:
    tree, slug = parse_request(ref)
    if git("rev-parse", "HEAD") != base or api(f"ref/heads/{ref}")["object"]["sha"] != base:
        raise ValueError("The request must start at current main")
    verify_tree(tree)
    if api("ref/heads/main")["object"]["sha"] != base:
        raise ValueError("Main moved during validation")
    commit = api(
        "commits",
        "POST",
        tree=tree,
        parents=[base],
        message=slug.replace("-", " ").capitalize(),
        author=IDENTITY,
        committer=IDENTITY,
    )
    if commit["tree"]["sha"] != tree or any(
        commit[role]["email"] != IDENTITY["email"] for role in ("author", "committer")
    ):
        raise ValueError("Unexpected commit metadata")
    api(f"refs/heads/{ref}", "PATCH", sha=commit["sha"], force=False)


if __name__ == "__main__":
    if (
        os.environ["GITHUB_REPOSITORY"] != REPO
        or os.environ["GITHUB_ACTOR"] != "slawton3"
        or os.environ["GITHUB_EVENT_NAME"] != "create"
        or os.environ["GITHUB_REF_TYPE"] != "branch"
    ):
        raise SystemExit("Unexpected event")
    publish(os.environ["GITHUB_REF_NAME"], os.environ["GITHUB_SHA"])
