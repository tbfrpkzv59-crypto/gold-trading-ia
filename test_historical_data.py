import unittest
from datetime import date

from historical_data import (
    HistoricalDataError,
    keep_trading_days,
    parse_daily_rows,
)


def row(day, price):
    return {"day": f"{day} 00:00:00", "avg_price": price}


class TestHistoricalData(unittest.TestCase):
    def test_parses_and_sorts(self):
        rows = [row("2026-12-04", "3712.17"), row("2026-12-03", "3709.74")]
        series = parse_daily_rows(rows)
        self.assertEqual(series[0], (date(2026, 12, 3), 3709.74))
        self.assertEqual(series[1], (date(2026, 12, 4), 3712.17))

    def test_rejects_empty_and_non_list(self):
        for bad in ([], {}, None, "x"):
            with self.assertRaises(HistoricalDataError):
                parse_daily_rows(bad)

    def test_rejects_bad_price(self):
        for price in ("abc", "-5", "0", "nan", None):
            with self.assertRaises(HistoricalDataError):
                parse_daily_rows([row("2026-12-03", price)])

    def test_rejects_bad_date_and_missing_fields(self):
        with self.assertRaises(HistoricalDataError):
            parse_daily_rows([{"day": "not a date", "avg_price": "1"}])
        with self.assertRaises(HistoricalDataError):
            parse_daily_rows([{"day": "2026-12-03 00:00:00"}])

    def test_rejects_duplicate_day(self):
        with self.assertRaises(HistoricalDataError):
            parse_daily_rows([row("2026-12-03", "1"), row("2026-12-03", "2")])

    def test_keeps_only_completed_weekdays(self):
        series = parse_daily_rows([
            row("2026-12-03", "10"),  # Thursday
            row("2026-12-04", "11"),  # Friday
            row("2026-12-05", "12"),  # Saturday
            row("2026-12-06", "13"),  # Sunday
            row("2026-12-07", "14"),  # Monday = today (incomplete)
        ])
        kept = keep_trading_days(series, date(2026, 12, 7))
        self.assertEqual([d for d, _ in kept], [date(2026, 12, 3), date(2026, 12, 4)])


if __name__ == "__main__":
    unittest.main()
