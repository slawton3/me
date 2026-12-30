"""Stable terminal and machine-readable views of the same review."""

import json
from dataclasses import asdict

from .model import Item, Review


def render_json(review: Review) -> str:
    # Keep the v1 schema independent of fields used only by other views.
    payload = {
        "version": 1,
        "as_of": review.as_of,
        "through": review.through,
        "overdue": [asdict(item) for item in review.overdue],
        "upcoming": [asdict(item) for item in review.upcoming],
        "waiting": [asdict(item) for item in review.waiting],
        "undated": [asdict(item) for item in review.undated],
    }
    return json.dumps(payload, default=str, indent=2, ensure_ascii=False)


def _row(item: Item) -> str:
    when = f"{item.due}  " if item.due else ""
    status = "[waiting] " if item.waiting and item.due else ""
    return f"  {when}{status}{item.title}  ({item.source}:{item.line})"


def _groups(review: Review) -> tuple[tuple[str, tuple[Item, ...]], ...]:
    return (
        ("Overdue", review.overdue),
        ("Due in window", review.upcoming),
        ("Waiting", review.waiting),
        ("Undated", review.undated),
    )


def render_summary(review: Review) -> str:
    lines = [f"Review · {review.as_of} through {review.through}"]
    lines.extend(f"{label}: {len(group)}" for label, group in _groups(review))
    later = f"After window: {review.later_count}"
    if review.next_due_after_window is not None:
        later += f" (next due {review.next_due_after_window})"
    lines.append(later)
    return "\n".join(lines)


def render_text(review: Review) -> str:
    lines = [f"Review · {review.as_of} through {review.through}"]
    for label, group in _groups(review):
        if group:
            lines.extend(["", f"{label} ({len(group)})"])
            lines.extend(map(_row, group))
    if len(lines) == 1:
        lines.append("Nothing to show in this window.")
    return "\n".join(lines)
