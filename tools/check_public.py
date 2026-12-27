"""Check the entire Git index before publication. Human review is still required."""

import re
import subprocess
import sys

_ALLOWED = re.compile(
    rb"(?:README|AGENTS|CONTRIBUTING|SECURITY)\.md|LICENSE|\.gitignore|\.gitattributes|"
    rb"pyproject\.toml|\.github/(?:workflows/[a-z0-9_-]+\.yml|dependabot\.yml|"
    rb"pull_request_template\.md)|(?:me|tools|tests)/[a-zA-Z0-9_]+\.py|"
    rb"(?:docs|examples/household(?:/[a-zA-Z0-9_-]+)*)/[a-zA-Z0-9_-]+\.md"
)
_PRIVATE_NAME = re.compile(
    rb"(?i)(?:^|[/_-])(?:passwords?|credentials?|secrets?|recovery[-_]codes?|"
    rb"seed[-_]phrases?|private[-_]keys?)(?:[./_-]|$)"
)
_SIGNALS = {
    "non-text or hidden control": r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]",
    "personal identifier": r"\b(?:[0-9]{3}-[0-9]{2}-[0-9]{4}|[0-9]{9}|[0-9]{13,19})\b",
    "home directory": r"(?i)(?:/(?:users|home)/|[a-z]:\\users\\)[^/\\\s]+",
    "private key": r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----",
    "access token": (
        r"\b(?:gh[pousr]_|github_pat_|sk-|xox[baprs]-)[a-zA-Z0-9_-]{16,}|"
        r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"
    ),
}


def _git(*args: str) -> bytes:
    return subprocess.check_output(
        ["git", "--no-replace-objects", *args], stderr=subprocess.DEVNULL
    )


def _problem(entry: bytes) -> str | None:
    metadata, name = entry.split(b"\t", 1)
    mode, oid, stage = metadata.split()
    if mode not in (b"100644", b"100755") or stage != b"0":
        return "unmerged or non-regular file"
    if not _ALLOWED.fullmatch(name) or _PRIVATE_NAME.search(name):
        return "unapproved path"

    # Read the indexed blob by object ID, never a working-tree path or symlink.
    object_id = oid.decode("ascii")
    if int(_git("cat-file", "-s", object_id)) > 1_048_576:
        return "file larger than 1 MiB"
    try:
        text = _git("cat-file", "blob", object_id).decode("utf-8")
    except UnicodeDecodeError:
        return "invalid UTF-8"
    for label, pattern in _SIGNALS.items():
        if re.search(pattern, text):
            return label
    return None


def main() -> int:
    try:
        index = _git("ls-files", "--stage", "--full-name", "-z", "--", ":/")
        if not index:
            print("Cannot check an empty index.", file=sys.stderr)
            return 1
        blocked = False
        for number, entry in enumerate(index.removesuffix(b"\0").split(b"\0"), 1):
            if problem := _problem(entry):
                # Keep CI logs free of file names and matched content.
                print(f"Blocked Git index entry {number}: {problem}", file=sys.stderr)
                blocked = True
        return int(blocked)
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("Cannot verify the Git index.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
