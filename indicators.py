def calculate_sma(prices, period):
“”“Calculate the Simple Moving Average.”””
if period <= 0:
raise ValueError(“Period must be positive.”)

if len(prices) < period:
    return None
window = prices[-period:]
return sum(window) / period

def calculate_ema(prices, period):
“”“Calculate the Exponential Moving Average.”””
if period <= 0:
raise ValueError(“Period must be positive.”)

if len(prices) < period:
    return None
multiplier = 2 / (period + 1)
ema = sum(prices[:period]) / period
for price in prices[period:]:
    ema = (price - ema) * multiplier + ema
return ema

def calculate_rsi(prices, period=14):
“”“Calculate RSI using average gains and losses.”””
if period <= 0:
raise ValueError(“Period must be positive.”)

if len(prices) < period + 1:
    return None
changes = [
    prices[i] - prices[i - 1]
    for i in range(1, len(prices))
]
gains = [max(change, 0) for change in changes]
losses = [max(-change, 0) for change in changes]
average_gain = sum(gains[:period]) / period
average_loss = sum(losses[:period]) / period
for i in range(period, len(changes)):
    average_gain = (
        average_gain * (period - 1) + gains[i]
    ) / period
    average_loss = (
        average_loss * (period - 1) + losses[i]
    ) / period
if average_loss == 0:
    return 100.0 if average_gain > 0 else 50.0
relative_strength = average_gain / average_loss
return 100 - (100 / (1 + relative_strength))
