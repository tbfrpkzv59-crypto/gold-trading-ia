import os
import sys
from datetime import datetime, timezone

from analysis_engine import analyze_market
from historical_data import HistoricalDataError, fetch_daily_avg, keep_trading_days

PROJECT_NAME = "Gold Trading AI"
SYMBOL = "XAU/USD"


def run_analysis(series, today):
    """Keep completed weekdays only, then run the analysis engine."""
    days = keep_trading_days(series, today)
    prices = [price for _, price in days]
    return days, analyze_market(prices)


def main():
    print("=" * 45)
    print(PROJECT_NAME)
    print("=" * 45)
    print(f"Market: {SYMBOL}")
    print("Mode: PAPER TRADING")
    print("Real trading: DISABLED")
    print("-" * 45)

    api_key = os.environ.get("GOLD_API_KEY")
    if not api_key:
        print("GOLD_API_KEY is missing.", file=sys.stderr)
        return 1
    try:
        series = fetch_daily_avg(api_key)
    except HistoricalDataError as exc:
        print(f"Historical data error: {exc}", file=sys.stderr)
        return 1

    today = datetime.now(timezone.utc).date()
    days, result = run_analysis(series, today)
    print("Series: DAILY AVERAGE price (not the daily close)")
    if days:
        print(f"Data: {len(days)} trading days, {days[0][0]} to {days[-1][0]}")
    print(f"Analysis status: {result['status']}")
    print(f"Signal: {result['signal']}")
    if result["status"] != "success":
        print(f"Message: {result.get('message', '')}", file=sys.stderr)
        return 1
    print(f"Assessment: {result['assessment']}")
    print(f"SMA 20: {result['sma20']:.2f}")
    print(f"SMA 50: {result['sma50']:.2f}")
    print(f"EMA 20: {result['ema20']:.2f}")
    print(f"RSI 14: {result['rsi14']:.2f}")
    print("-" * 45)
    print("Note: strategy NOT backtested; analysis only, no trades.")
    print("=" * 45)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
