"""Behavior of the self-contained HTML export."""

import unittest
from datetime import date

from me.html import render_html
from me.model import Item, make_review

TODAY = date(2030, 2, 27)


class HtmlTests(unittest.TestCase):
    def test_task_and_filename_are_never_markup(self) -> None:
        task = Item('</bdi><img src="https://example.test/x">', "A&B/<script>.md", 7)
        html = render_html(make_review([task], TODAY, 7))

        self.assertIn("&lt;/bdi&gt;&lt;img src=&quot;https://example.test/x&quot;&gt;", html)
        self.assertIn("A&amp;B/&lt;script&gt;.md", html)
        self.assertIn("line 7", html)
        self.assertNotIn("<script", html)
        self.assertNotIn("<img", html)
        self.assertIn("Content-Security-Policy", html)
        self.assertIn("default-src 'none'", html)

    def test_dated_follow_up_is_visible_once_with_its_status(self) -> None:
        tasks = [
            Item("Call the library", "books.md", 8, TODAY, waiting=True),
            Item("Return book", "books.md", 9, date(2030, 3, 2)),
        ]
        html = render_html(make_review(tasks, TODAY, 7))

        self.assertEqual(html.count("Call the library"), 1)
        self.assertIn('<time datetime="2030-02-27">Today</time>', html)
        self.assertIn('<time datetime="2030-03-02">2030-03-02</time>', html)
        self.assertIn("<span>Waiting</span>", html)
        self.assertIn('<a href="#upcoming"><strong>2</strong>', html)
        self.assertIn("through <time>2030-03-05</time>", html)

    def test_section_links_target_focusable_regions_named_by_visible_headings(self) -> None:
        html = render_html(make_review([Item("Return book", "books.md", 1, TODAY)], TODAY, 7))

        for title in ("Overdue", "Upcoming", "Waiting", "Undated"):
            key = title.lower()
            with self.subTest(section=key):
                self.assertIn(f'href="#{key}"', html)
                self.assertIn(
                    f'<section id="{key}" tabindex="-1" aria-labelledby="{key}-heading">',
                    html,
                )
                self.assertEqual(html.count(f'id="{key}-heading"'), 1)
                self.assertIn(f'<h2 id="{key}-heading">{title}</h2>', html)

    def test_empty_review_has_working_local_links_and_no_blank_lists(self) -> None:
        html = render_html(make_review([], TODAY, 1))

        for section in ("overdue", "upcoming", "waiting", "undated", "top"):
            self.assertIn(f'href="#{section}"', html)
            self.assertIn(f'id="{section}"', html)
        self.assertNotIn("<ul", html)
        self.assertNotIn("through", html)
        self.assertNotIn("https:", html)
        self.assertNotIn("http:", html)
