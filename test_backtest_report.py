import unittest
from datetime import date, timedelta

from backtest import format_report
from test_backtest import synthetic_prices


class TestReportBreakdown(unittest.TestCase):
    def test_report_has_direction_and_concentration_lines(self):
        prices = synthetic_prices(200)
        days = [(date(2026, 1, 1) + timedelta(days=i), p) for i, p in enumerate(prices)]
        text = format_report(days)
        self.assertIn("LONG trades:", text)
        self.assertIn("SHORT trades:", text)
        self.assertIn("Best 5 trades P&L:", text)


if __name__ == "__main__":
    unittest.main()
