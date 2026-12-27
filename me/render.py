"""Stable terminal and machine-readable views of the same review."""

import json
from dataclasses import asdict

from .model import Item, Review


def render_json(review: Review) -> str:
    return json.dumps({"version": 1, **asdict(review)}, default=str, indent=2, ensure_ascii=False)


def _row(item: Item) -> str:
    when = f"{item.due}  " if item.due else ""
    status = "[waiting] " if item.waiting and item.due else ""
    return f"  {when}{status}{item.title}  ({item.source}:{item.line})"


def render_text(review: Review) -> str:
    lines = [f"Review · {review.as_of} through {review.through}"]
    for label, group in (
        ("Overdue", review.overdue),
        ("Due in window", review.upcoming),
        ("Waiting", review.waiting),
        ("Undated", review.undated),
    ):
        if group:
            lines.extend(["", f"{label} ({len(group)})"])
            lines.extend(map(_row, group))
    if len(lines) == 1:
        lines.append("Nothing to show in this window.")
    return "\n".join(lines)
