import unittest
from datetime import date, timedelta

from main import run_analysis


def make_series(count, start=date(2026, 9, 1), base=3500.0):
    series = []
    for i in range(count):
        series.append((start + timedelta(days=i), base + (i % 7) * 3 + i * 0.5))
    return series


class TestRunAnalysis(unittest.TestCase):
    def test_success_with_enough_weekdays(self):
        series = make_series(100)
        days, result = run_analysis(series, date(2026, 12, 7))
        self.assertGreaterEqual(len(days), 51)
        self.assertEqual(result["status"], "success")

    def test_weekends_and_today_are_removed(self):
        series = make_series(100)
        days, _ = run_analysis(series, date(2026, 12, 7))
        for d, _price in days:
            self.assertLess(d.weekday(), 5)
            self.assertLess(d, date(2026, 12, 7))

    def test_insufficient_data(self):
        series = make_series(20)
        days, result = run_analysis(series, date(2026, 12, 7))
        self.assertEqual(result["status"], "insufficient_data")


if __name__ == "__main__":
    unittest.main()
