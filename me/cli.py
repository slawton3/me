"""Command line entry point. Diagnostics stay on stderr."""

import argparse
import sys
from datetime import date
from pathlib import Path

from .html import render_html
from .markdown import calendar_date
from .model import make_review
from .notebook import initialize, load
from .render import render_json, render_text

_RENDER = {"text": render_text, "json": render_json, "html": render_html}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="me", description="Review a local Markdown notebook.")
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="start a private notebook in a new folder outside Git")
    init.add_argument("folder", type=Path)
    check = commands.add_parser("check", help="validate all open tasks")
    check.add_argument("folder", type=Path)
    review = commands.add_parser("review", help="show overdue, upcoming and undated tasks")
    review.add_argument("folder", type=Path)
    review.add_argument("--as-of", metavar="YYYY-MM-DD", help="first day (default: local today)")
    review.add_argument(
        "--days", type=int, default=7, help="window including first day (default: 7)"
    )
    review.add_argument("--format", choices=tuple(_RENDER), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "init":
            initialize(args.folder)
            print("Created tasks.md. Keep your notebook outside the source repository.")
            return 0
        notebook = load(args.folder)
        if notebook.problems:
            for problem in notebook.problems:
                location = f"{problem.source}:{problem.line}" if problem.line else problem.source
                print(f"{location}: {problem.message}", file=sys.stderr)
            return 1
        if args.command == "check":
            print(f"OK · {notebook.files} Markdown files · {len(notebook.items)} open tasks")
            return 0
        anchor = calendar_date(args.as_of) if args.as_of is not None else date.today()
        review = make_review(notebook.items, anchor, args.days)
        report = _RENDER[args.format](review)
        # Redirected HTML must match its UTF-8 declaration even on legacy code pages.
        buffer = getattr(sys.stdout, "buffer", None)
        if args.format == "html" and buffer is not None and not sys.stdout.isatty():
            buffer.write((report + "\n").encode("utf-8"))
        else:
            print(report)
        return 0
    except (OSError, ValueError) as exc:
        print(f"me: {exc}", file=sys.stderr)
        return 2
