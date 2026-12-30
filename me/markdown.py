"""Parse the small checklist dialect documented in docs/format.md."""

import re
from dataclasses import dataclass
from datetime import date

from .model import Item

_CHECKBOX = re.compile(r"^[ \t]*[-*+]\s+\[([ xX])\](?:\s+(.*))?$")
_MISSING_SPACE = re.compile(r"^[ \t]*[-*+]\s+\[ \]\S")
_FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")
_DUE = re.compile(r"@due\((.+)\)")


@dataclass(frozen=True, slots=True)
class Problem:
    source: str
    line: int
    message: str


def calendar_date(value: str) -> date:
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise ValueError("expected a valid date in YYYY-MM-DD form")


def _item(body: str, source: str, line: int, *, strict: bool) -> Item:
    if _CONTROL.search(body):
        raise ValueError("unexpected control character in task")
    due = None
    waiting = False
    words = []
    for word in body.split():
        if match := _DUE.fullmatch(word):
            if due is not None:
                raise ValueError("duplicate @due")
            due = calendar_date(match[1])
        elif strict and re.fullmatch(r"@du\([0-9]{4}-[0-9]{2}-[0-9]{2}\)", word):
            raise ValueError("use @due(YYYY-MM-DD) instead of @du(...)")
        elif word == "@waiting":
            if waiting:
                raise ValueError("duplicate @waiting")
            waiting = True
        elif word.lower().startswith(("@due", "@waiting")):
            raise ValueError("expected @due(YYYY-MM-DD) or @waiting as a separate word")
        else:
            words.append(word)
    if not words:
        raise ValueError("missing task title")
    return Item(" ".join(words), source, line, due, waiting)


def parse(text: str, source: str, *, strict: bool = False) -> tuple[list[Item], list[Problem]]:
    items: list[Item] = []
    problems: list[Problem] = []
    fence = ""
    opening_line = 0
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            marker = line.strip()
            if marker.startswith(fence) and not marker.strip(fence[0]):
                fence = ""
            continue
        if start := _FENCE.match(line):
            fence = start[1]
            opening_line = number
            continue
        task = _CHECKBOX.match(line)
        if task and task[1] == " ":
            try:
                items.append(_item(task[2] or "", source, number, strict=strict))
            except ValueError as exc:
                problems.append(Problem(source, number, str(exc)))
        elif strict and _MISSING_SPACE.match(line):
            problems.append(Problem(source, number, "add a space after [ ]"))
    if fence:
        problems.append(Problem(source, opening_line, "unclosed code fence"))
    return items, problems
