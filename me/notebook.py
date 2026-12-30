"""Read an explicitly selected notebook. Only initialization writes to disk."""

import os
from dataclasses import dataclass
from pathlib import Path

from .markdown import Problem, parse
from .model import Item

_STARTER = """# Weekly review

- [ ] Pick a day to review this list
- [ ] Ask for an update on a repair @waiting

Add a date to a checkbox with `@due(2030-04-15)`. Replace the examples with your own tasks.
Check off completed tasks with `[x]`. Keep this folder private.
"""


@dataclass(frozen=True, slots=True)
class Notebook:
    items: tuple[Item, ...]
    problems: tuple[Problem, ...]
    files: int


def initialize(root: Path) -> None:
    """Require a new directory outside any visible Git checkout."""
    if any((parent / ".git").exists() for parent in root.resolve().parents):
        raise ValueError("choose a new folder outside Git")
    try:
        root.mkdir(mode=0o700)
    except FileExistsError:
        raise ValueError("destination already exists, choose a new folder") from None
    with (root / "tasks.md").open("x", encoding="utf-8") as stream:
        stream.write(_STARTER)


def _raise(error: OSError) -> None:
    raise error


def load(root: Path, *, strict: bool = False) -> Notebook:
    if root.is_symlink() or not root.is_dir():
        raise ValueError("expected a notebook directory, not a file or symbolic link")
    items: list[Item] = []
    problems: list[Problem] = []
    files = 0
    for directory, dirs, names in os.walk(root, onerror=_raise, followlinks=False):
        folder = Path(directory)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and not (folder / d).is_symlink())
        for name in sorted(names):
            if name.startswith(".") or not name.lower().endswith(".md"):
                continue
            path = folder / name
            if path.is_symlink() or not path.is_file():
                continue
            files += 1
            source = path.relative_to(root).as_posix()
            if not source.isprintable():
                raise ValueError("non-printable character in Markdown path")
            try:
                content = path.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                problems.append(Problem(source, 0, "expected UTF-8 Markdown"))
                continue
            found, errors = parse(content, source, strict=strict)
            items.extend(found)
            problems.extend(errors)
    if not files:
        raise ValueError("no Markdown files found")
    return Notebook(tuple(items), tuple(problems), files)
