import unittest
from datetime import date, timedelta

from me.model import Item, make_review


class ReviewTests(unittest.TestCase):
    def test_window_includes_today_and_ends_on_day_seven(self) -> None:
        tasks = [Item(str(d), "test.md", d, date(2028, 2, d)) for d in range(21, 30)]
        review = make_review(reversed(tasks), date(2028, 2, 22), 7)
        self.assertEqual(review.through, date(2028, 2, 28))
        self.assertEqual(review.overdue, (tasks[0],))
        self.assertEqual(review.upcoming, tuple(tasks[1:8]))

    def test_each_visible_task_appears_once_across_calendar_boundaries(self) -> None:
        windows = (
            (date(2029, 12, 31), 2, date(2030, 1, 1)),
            (date(2028, 2, 28), 3, date(2028, 3, 1)),
            (date(2028, 2, 29), 1, date(2028, 2, 29)),
        )
        day = timedelta(days=1)
        for start, days, end in windows:
            with self.subTest(start=start, days=days):
                late = Item("Return key", "tasks.md", 1, start - day, waiting=True)
                first = Item("Call", "tasks.md", 2, start)
                last = Item("Call", "tasks.md", 3, end, waiting=True)
                later = Item("Get quote", "tasks.md", 4, end + day, waiting=True)
                blocked = Item("Await reply", "tasks.md", 5, waiting=True)
                undated = Item("Sort tools", "tasks.md", 6)

                review = make_review([later, blocked, last, first, undated, late], start, days)

                self.assertEqual(review.through, end)
                self.assertEqual(review.overdue, (late,))
                self.assertEqual(review.upcoming, (first, last))
                self.assertEqual(review.waiting, (blocked,))
                self.assertEqual(review.undated, (undated,))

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
