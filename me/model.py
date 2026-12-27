"""Calendar rules. The caller supplies the clock and all task data."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True, slots=True)
class Item:
    title: str
    source: str
    line: int
    due: date | None = None
    waiting: bool = False


@dataclass(frozen=True, slots=True)
class Review:
    as_of: date
    through: date
    overdue: tuple[Item, ...]
    upcoming: tuple[Item, ...]
    waiting: tuple[Item, ...]
    undated: tuple[Item, ...]


def make_review(items: Iterable[Item], as_of: date, days: int) -> Review:
    """Partition open items once. A dated follow-up stays visible even when blocked."""
    if days < 1:
        raise ValueError("days must be positive")
    try:
        through = as_of + timedelta(days=days - 1)
    except OverflowError:
        raise ValueError("review extends beyond the supported calendar") from None

    overdue: list[Item] = []
    upcoming: list[Item] = []
    waiting: list[Item] = []
    undated: list[Item] = []
    for item in sorted(items, key=lambda i: (i.due or date.max, i.source, i.line)):
        if item.due is None:
            (waiting if item.waiting else undated).append(item)
        elif item.due < as_of:
            overdue.append(item)
        elif item.due <= through:
            upcoming.append(item)

    return Review(as_of, through, tuple(overdue), tuple(upcoming), tuple(waiting), tuple(undated))
