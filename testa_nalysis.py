import unittest

from indicators import calculate_sma, calculate_ema, calculate_rsi
from analysis_engine import analyze_market


class TestIndicators(unittest.TestCase):

    def test_sma(self):
        self.assertEqual(
            calculate_sma([10, 20, 30, 40], 2),
            35
        )

    def test_ema(self):
        result = calculate_ema([10, 20, 30, 40], 2)
        self.assertAlmostEqual(result, 35.0, places=2)

    def test_rsi(self):
        result = calculate_rsi(list(range(1, 17)), 14)
        self.assertEqual(result, 100.0)

    def test_insufficient_prices(self):
        self.assertIsNone(calculate_sma([10, 20], 5))


class TestAnalysisEngine(unittest.TestCase):

    def test_insufficient_data(self):
        result = analyze_market([2000, 2010, 2020])
        self.assertEqual(result["status"], "insufficient_data")

    def test_invalid_data(self):
        result = analyze_market([2000, -10, 2020])
        self.assertEqual(result["status"], "invalid_data")

    def test_valid_data(self):
        prices = [2000 + i for i in range(60)]
        result = analyze_market(prices)

        self.assertEqual(result["status"], "success")
        self.assertIn(
            result["assessment"],
            ["BULLISH", "BEARISH", "NEUTRAL"]
        )


if __name__ == "__main__":
    unittest.main()
