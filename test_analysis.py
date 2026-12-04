import unittest
from analysis_engine import analyze_market


class TestAnalysis(unittest.TestCase):

    def test_invalid_data(self):
        result = analyze_market([2000, -10, 2020])
        self.assertEqual(result["status"], "invalid_data")

    def test_insufficient_data(self):
        result = analyze_market([2000, 2010, 2020])
        self.assertEqual(result["status"], "insufficient_data")

    def test_valid_data(self):
        prices = [2000 + i for i in range(60)]
        result = analyze_market(prices)

        self.assertEqual(result["status"], "success")
        self.assertIn(
            result["assessment"],
            ["Bullish trend", "Bearish trend", "No clear trend"]
        )


if __name__ == "__main__":
    unittest.main()
