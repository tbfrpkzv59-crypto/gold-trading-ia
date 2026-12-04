from datetime import datetime

from analysis_engine import analyze_market

PROJECT_NAME = “Gold Trading AI”
SYMBOL = “XAU/USD”

def main():
print(”=” * 45)
print(PROJECT_NAME)
print(”=” * 45)
print(f”Market: {SYMBOL}”)
print(“Mode: PAPER TRADING”)
print(f”System time: {datetime.now()}”)
print(“Real trading: DISABLED”)
print(”-” * 45)

# Sample prices for testing the analysis engine.
# These are NOT live gold prices.
prices = [2000 + i for i in range(60)]
print("Analysis: Running...")
result = analyze_market(prices)
print(f"Analysis status: {result['status']}")
print(f"Signal: {result['signal']}")
print(f"Assessment: {result['assessment']}")
if result["status"] == "success":
    print(f"SMA 20: {result['sma20']:.2f}")
    print(f"SMA 50: {result['sma50']:.2f}")
    print(f"EMA 20: {result['ema20']:.2f}")
    print(f"RSI 14: {result['rsi14']:.2f}")
print("-" * 45)
print("Note: Sample data only; no live prices or trades.")
print("=" * 45)

if name == “main”:
main()
