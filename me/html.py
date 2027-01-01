"""Render a standalone review. Keep task text and source paths as plain text."""

from datetime import date
from html import escape

from .model import Item, Review

_STYLE = """
* { box-sizing: border-box }
body {
  margin: auto; max-width: 58rem; padding: clamp(1rem, 5vw, 3.5rem);
  color: #153d37; background: #faf9f5; font: 1rem/1.5 system-ui, sans-serif;
}
header, footer, li { display: flex; align-items: baseline; justify-content: space-between; gap: 1em }
header { padding-bottom: .7rem; border-bottom: 2px solid; font-size: .875rem }
header strong { font: bold 1.5rem Georgia, serif; letter-spacing: -.05em }
h1, h2 { font-family: Georgia, serif; font-weight: normal; line-height: 1.15 }
h1 { margin: .75em 0 .18em; font-size: clamp(2.25rem, 7vw, 4.25rem); letter-spacing: -.04em }
p, ul { margin: 0; padding: 0 }
nav { display: grid; grid-template-columns: repeat(4, 1fr); margin: 2rem 0; background: #153d37 }
nav a { padding: .875em 1em; color: white; text-decoration: none; font-size: .9rem }
nav a:hover { text-decoration: underline }
nav a:focus-visible { outline: 3px solid #f7c578; outline-offset: -4px }
nav strong { display: block; font: 2rem Georgia, serif }
section { scroll-margin: 1rem; margin-top: 2rem }
h2 { padding-bottom: .45em; margin: 0; border-bottom: 1px solid; font-size: 1.65rem }
#overdue h2, #overdue time { color: #983d24 }
li, section p { border-bottom: 1px solid #d4dad4; padding: .9rem 0 }
li { font-weight: 550; overflow-wrap: anywhere }
li time { font-weight: 500; font-size: .9rem; white-space: nowrap }
small, section p, footer { font-size: .875rem; color: #52625d; font-weight: normal }
small { display: block; margin-top: .25em }
small span { color: #7b5117; font-weight: 600 }
footer { margin-top: 2.25rem }
footer a { color: inherit }
@media (max-width: 36rem) {
  nav { grid-template-columns: repeat(2, 1fr) }
  li, footer { flex-direction: column; gap: .25em; align-items: stretch }
}
@media print {
  body { color: black; background: white; padding: 0; font-size: 10pt }
  nav, footer a { display: none }
  h1, h2 { break-after: avoid }
  li { break-inside: avoid }
}
"""


def _row(item: Item, today: date) -> str:
    deadline = ""
    if item.due is not None:
        iso = item.due.isoformat()
        label = "Today" if item.due == today else iso
        deadline = f'<time datetime="{iso}">{label}</time>'
    status = "<span>Waiting</span> · " if item.waiting else ""
    return (
        f"<li><div><bdi>{escape(item.title)}</bdi>"
        f"<small>{status}<bdi>{escape(item.source)}</bdi> · line {item.line}</small>"
        f"</div>{deadline}</li>"
    )


def _section(key: str, title: str, items: tuple[Item, ...], empty: str, today: date) -> str:
    if items:
        rows = "".join(_row(item, today) for item in items)
        body = f'<ul role="list">{rows}</ul>'
    else:
        body = f"<p>{empty}</p>"
    return (
        f'<section id="{key}" tabindex="-1" aria-labelledby="{key}-heading">'
        f'<h2 id="{key}-heading">{title}</h2>{body}</section>'
    )


def render_html(review: Review) -> str:
    """Return an offline report with in-page navigation and no active content."""
    groups = (
        ("overdue", "Overdue", review.overdue, "Nothing is overdue."),
        ("upcoming", "Upcoming", review.upcoming, "Nothing is due in this window."),
        ("waiting", "Waiting", review.waiting, "No undated tasks are waiting."),
        ("undated", "Undated", review.undated, "No other tasks are undated."),
    )
    links = "".join(
        f'<a href="#{key}"><strong>{len(items)}</strong> {title}</a>'
        for key, title, items, _ in groups
    )
    sections = "".join(
        _section(key, title, items, empty, review.as_of) for key, title, items, empty in groups
    )
    start, end = review.as_of.isoformat(), review.through.isoformat()
    window = f"<time>{start}</time>"
    if start != end:
        window += f" through <time>{end}</time>"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy"
      content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Household review · {start}</title>
<style>{_STYLE}</style>
</head>
<body id="top">
<header><strong>Me</strong>Offline snapshot</header>
<main>
<h1>Household review</h1>
<p>{window}</p>
<nav aria-label="Tasks by section">{links}</nav>
{sections}
</main>
<footer>Edit the Markdown files and rebuild to refresh this review.<a href="#top">Back to top</a></footer>
</body>
</html>"""
