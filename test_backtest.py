import unittest
from datetime import date, timedelta

from backtest import (
    MIN_BARS,
    buy_and_hold,
    format_report,
    generate_positions,
    run_backtest,
)


def synthetic_prices(count):
    price = 3500.0
    out = []
    for i in range(count):
        price += ((i * 37) % 11 - 5) * 2.0 + (1.5 if (i // 40) % 2 == 0 else -1.5)
        out.append(price)
    return out


class TestGeneratePositions(unittest.TestCase):
    def test_length_and_early_days_are_flat(self):
        prices = synthetic_prices(120)
        positions = generate_positions(prices)
        self.assertEqual(len(positions), len(prices))
        self.assertTrue(all(p == 0 for p in positions[: MIN_BARS - 1]))
        self.assertTrue(all(p in (-1, 0, 1) for p in positions))

    def test_no_look_ahead(self):
        prices = synthetic_prices(120)
        changed = prices[:100] + [p + 500.0 for p in prices[100:]]
        self.assertEqual(
            generate_positions(prices)[:100],
            generate_positions(changed)[:100],
        )


class TestRunBacktest(unittest.TestCase):
    def test_long_executes_next_day_and_exits_next_day(self):
        result = run_backtest([100, 110, 120, 130], [1, 1, 0, 0], 0.0)
        self.assertEqual(result["n_trades"], 1)
        self.assertEqual(result["trades"][0]["entry"], 110)
        self.assertEqual(result["trades"][0]["exit"], 130)
        self.assertAlmostEqual(result["net_pnl"], 20.0)

    def test_short_closed_at_last_price(self):
        result = run_backtest([100, 90, 80], [-1, -1, 0], 0.0)
        self.assertEqual(result["n_trades"], 1)
        self.assertAlmostEqual(result["net_pnl"], 10.0)

    def test_flip_and_costs(self):
        prices = [100, 110, 120, 100]
        positions = [1, -1, -1, 0]
        free = run_backtest(prices, positions, 0.0)
        paid = run_backtest(prices, positions, 1.0)
        self.assertEqual(free["n_trades"], 2)
        self.assertAlmostEqual(free["net_pnl"], 30.0)
        self.assertEqual(paid["fills"], 4)
        self.assertAlmostEqual(paid["net_pnl"], 26.0)
        self.assertAlmostEqual(sum(t["pnl"] for t in paid["trades"]), 26.0)

    def test_max_drawdown(self):
        result = run_backtest([100, 110, 100, 120], [1, 1, 1, 0], 0.0)
        self.assertAlmostEqual(result["max_drawdown"], 10.0)

    def test_no_signal_means_no_trades(self):
        result = run_backtest([100, 101, 102], [0, 0, 0], 1.0)
        self.assertEqual(result["n_trades"], 0)
        self.assertEqual(result["net_pnl"], 0.0)
        self.assertIsNone(result["win_rate"])

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            run_backtest([100, 101], [1], 0.0)
        with self.assertRaises(ValueError):
            run_backtest([100], [1], 0.0)


class TestReport(unittest.TestCase):
    def test_buy_and_hold(self):
        prices = list(range(100, 100 + MIN_BARS + 10))
        self.assertAlmostEqual(
            buy_and_hold(prices, 1.0), prices[-1] - prices[MIN_BARS] - 2.0
        )

    def test_report_runs(self):
        prices = synthetic_prices(150)
        days = [(date(2026, 1, 1) + timedelta(days=i), p) for i, p in enumerate(prices)]
        text = format_report(days)
        self.assertIn("BACKTEST", text)
        self.assertIn("DAILY AVERAGE", text)
        self.assertIn("do NOT prove", text)

    def test_report_rejects_short_series(self):
        days = [(date(2026, 1, 1) + timedelta(days=i), 3500.0 + i) for i in range(30)]
        with self.assertRaises(ValueError):
            format_report(days)


if __name__ == "__main__":
    unittest.main()
