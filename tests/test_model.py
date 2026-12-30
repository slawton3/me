import unittest
from datetime import date

from me.model import Item, make_review


class ReviewTests(unittest.TestCase):
    def test_window_includes_today_and_ends_on_day_seven(self) -> None:
        tasks = [Item(str(d), "test.md", d, date(2028, 2, d)) for d in range(21, 30)]
        review = make_review(reversed(tasks), date(2028, 2, 22), 7)
        self.assertEqual(review.through, date(2028, 2, 28))
        self.assertEqual(review.overdue, (tasks[0],))
        self.assertEqual(review.upcoming, tuple(tasks[1:8]))

    def test_waiting_never_hides_a_follow_up(self) -> None:
        today = date(2028, 3, 1)
        overdue = Item("Quote", "a.md", 1, date(2028, 2, 29), waiting=True)
        due = Item("Call", "b.md", 2, today, waiting=True)
        unscheduled = Item("Plan", "a.md", 2)
        waiting = Item("Reply", "a.md", 3, waiting=True)
        result = make_review([due, unscheduled, waiting, overdue], today, 1)
        self.assertEqual(result.overdue, (overdue,))
        self.assertEqual(result.upcoming, (due,))
        self.assertEqual(result.waiting, (waiting,))
        self.assertEqual(result.undated, (unscheduled,))

    def test_ties_keep_source_order_and_duplicate_titles(self) -> None:
        tasks = [Item("Check", path, n) for path, n in [("a.md", 2), ("a.md", 10), ("b.md", 1)]]
        self.assertEqual(make_review(reversed(tasks), date.min, 1).undated, tuple(tasks))

    def test_invalid_windows(self) -> None:
        for length in (-1, 0, 2, 10**15):
            with self.subTest(length=length), self.assertRaises(ValueError):
                make_review([], date.max, length)

    def test_count_future_dates_once_and_exclude_the_last_day_of_the_window(self) -> None:
        tasks = (
            Item("Later", "a.md", 1, date(2031, 2, 5)),
            Item("In window", "a.md", 2, date(2030, 12, 31)),
            Item("Follow up", "a.md", 3, date(2031, 1, 1), waiting=True),
            Item("Same date", "a.md", 4, date(2031, 1, 1)),
            Item("No date", "a.md", 5),
        )
        review = make_review(iter(tasks), date(2030, 12, 31), 1)
        self.assertEqual(review.upcoming, (tasks[1],))
        self.assertEqual(review.later_count, 3)
        self.assertEqual(review.next_due_after_window, date(2031, 1, 1))
        self.assertEqual(review.waiting, ())
        self.assertEqual(review.undated, (tasks[4],))
