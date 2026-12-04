import unittest

from indicators import calculate_sma, calculate_ema, calculate_rsi


class TestIndicators(unittest.TestCase):

    def test_sma_calculation(self):
        self.assertEqual(calculate_sma([1, 2, 3, 4, 5], 3), 4.0)

    def test_sma_insufficient_data(self):
        self.assertIsNone(calculate_sma([1, 2], 3))

    def test_sma_invalid_period(self):
        with self.assertRaises(ValueError):
            calculate_sma([1, 2, 3], 0)

    def test_ema_calculation(self):
        self.assertAlmostEqual(
            calculate_ema([1, 2, 3, 4, 5], 3),
            4.0
        )

    def test_ema_insufficient_data(self):
        self.assertIsNone(calculate_ema([1, 2], 3))

    def test_ema_invalid_period(self):
        with self.assertRaises(ValueError):
            calculate_ema([1, 2, 3], -1)

    def test_rsi_uptrend(self):
        prices = list(range(1, 17))
        self.assertAlmostEqual(calculate_rsi(prices, 14), 100.0)

    def test_rsi_downtrend(self):
        prices = list(range(30, 14, -1))
        self.assertAlmostEqual(calculate_rsi(prices, 14), 0.0)

    def test_rsi_flat_market(self):
        prices = [100] * 15
        self.assertAlmostEqual(calculate_rsi(prices, 14), 50.0)

    def test_rsi_insufficient_data(self):
        self.assertIsNone(calculate_rsi([1, 2, 3], 14))

    def test_rsi_invalid_period(self):
        with self.assertRaises(ValueError):
            calculate_rsi([1, 2, 3], 0)


if __name__ == "__main__":
    unittest.main()
