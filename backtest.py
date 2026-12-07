import os
import sys
from datetime import datetime, timezone

from analysis_engine import analyze_market
from historical_data import HistoricalDataError, fetch_daily_avg, keep_trading_days

MIN_BARS = 51          # minimum prices needed by analyze_market()
COSTS = (0.0, 1.0, 2.0, 5.0)   # TEST VALUES in USD per fill, not real broker costs


def generate_positions(prices):
    """positions[i] is decided using prices[0..i] ONLY (no future data).

    +1 = long, -1 = short, 0 = flat.
    """
    positions = []
    for i in range(len(prices)):
        if i + 1 < MIN_BARS:
            positions.append(0)
            continue
        signal = analyze_market(prices[: i + 1])["signal"]
        if signal == "BULLISH":
            positions.append(1)
        elif signal == "BEARISH":
            positions.append(-1)
        else:
            positions.append(0)
    return positions


def run_backtest(prices, positions, cost_per_fill):
    """Position decided after day i is executed at prices[i + 1].

    One unit, no leverage. Every open and every close costs cost_per_fill.
    Any open position is closed at the last price.
    """
    n = len(prices)
    if n != len(positions) or n < 2:
        raise ValueError("prices and positions must have the same length (>= 2).")
    state = {"current": 0, "entry": None, "entry_index": None,
             "realized": 0.0, "fills": 0}
    trades = []

    def open_position(index, direction):
        state["current"] = direction
        state["entry"] = prices[index]
        state["entry_index"] = index
        state["realized"] -= cost_per_fill
        state["fills"] += 1

    def close_position(index):
        gross = state["current"] * (prices[index] - state["entry"])
        state["realized"] += gross - cost_per_fill
        state["fills"] += 1
        trades.append({
            "direction": state["current"],
            "entry_index": state["entry_index"],
            "exit_index": index,
            "entry": state["entry"],
            "exit": prices[index],
            "pnl": gross - 2 * cost_per_fill,
        })
        state["current"] = 0
        state["entry"] = None
        state["entry_index"] = None

    equity = [0.0]
    for j in range(1, n):
        target = positions[j - 1]
        if target != state["current"]:
            if state["current"] != 0:
                close_position(j)
            if target != 0:
                open_position(j, target)
        unrealized = 0.0
        if state["current"] != 0:
            unrealized = state["current"] * (prices[j] - state["entry"])
        equity.append(state["realized"] + unrealized)
    if state["current"] != 0:
        close_position(n - 1)
        equity[-1] = state["realized"]

    peak = equity[0]
    max_drawdown = 0.0
    for value in equity:
        peak = max(peak, value)
        max_drawdown = max(max_drawdown, peak - value)
    wins = sum(1 for t in trades if t["pnl"] > 0)
    return {
        "trades": trades,
        "n_trades": len(trades),
        "net_pnl": state["realized"],
        "win_rate": (wins / len(trades)) if trades else None,
        "max_drawdown": max_drawdown,
        "fills": state["fills"],
    }


def buy_and_hold(prices, cost_per_fill):
    return prices[-1] - prices[MIN_BARS] - 2 * cost_per_fill


def split_by_exit(trades, n):
    """First 60% / last 40% of the tradable period, by trade exit day."""
    cut = MIN_BARS + int(0.6 * (n - MIN_BARS))
    first = [t for t in trades if t["exit_index"] < cut]
    second = [t for t in trades if t["exit_index"] >= cut]
    return first, second


def format_report(days, costs=COSTS):
    prices = [p for _, p in days]
    if len(prices) < MIN_BARS + 2:
        raise ValueError("Not enough trading days for a backtest.")
    positions = generate_positions(prices)
    lines = [
        "BACKTEST (long + short, 1 unit, no leverage)",
        "Series: DAILY AVERAGE price (not the daily close)",
        "Entry/exit price = average price of the day AFTER the signal (approximation).",
        f"Days: {len(prices)}  ({days[0][0]} to {days[-1][0]})  First tradable day: {days[MIN_BARS][0]}",
        "Costs below are TEST VALUES, not real broker costs.",
        "",
        "cost/fill | trades | net P&L | win rate | max drawdown | buy&hold",
    ]
    results = {}
    for cost in costs:
        result = run_backtest(prices, positions, cost)
        results[cost] = result
        rate = "n/a" if result["win_rate"] is None else f"{result['win_rate'] * 100:.0f}%"
        lines.append(
            f"{cost:9.2f} | {result['n_trades']:6d} | {result['net_pnl']:8.2f} | "
            f"{rate:>8} | {result['max_drawdown']:12.2f} | {buy_and_hold(prices, cost):8.2f}"
        )
    base = results[costs[0]]
    first, second = split_by_exit(base["trades"], len(prices))
    lines += [
        "",
        "Cost 0 only, by period (trades grouped by exit day):",
        f"  First 60%: {len(first)} trades, P&L {sum(t['pnl'] for t in first):.2f}",
        f"  Last 40%:  {len(second)} trades, P&L {sum(t['pnl'] for t in second):.2f}",
    ]
    longs = [t for t in base["trades"] if t["direction"] == 1]
    shorts = [t for t in base["trades"] if t["direction"] == -1]
    ranked = sorted(base["trades"], key=lambda t: t["pnl"], reverse=True)
    top5 = sum(t["pnl"] for t in ranked[:5])
    rest = sum(t["pnl"] for t in ranked[5:])
    lines += [
        f"  LONG trades:  {len(longs)}, P&L {sum(t['pnl'] for t in longs):.2f}",
        f"  SHORT trades: {len(shorts)}, P&L {sum(t['pnl'] for t in shorts):.2f}",
        f"  Best 5 trades P&L: {top5:.2f}  All other trades P&L: {rest:.2f}",
        "",
        "Trades (cost 0): direction | entry date -> exit date | P&L",
    ]
    for t in base["trades"]:
        side = "LONG " if t["direction"] == 1 else "SHORT"
        lines.append(
            f"  {side} {days[t['entry_index']][0]} -> {days[t['exit_index']][0]}  {t['pnl']:8.2f}"
        )
    lines += [
        "",
        "WARNING: few trades, one market period, averaged prices.",
        "These numbers do NOT prove the strategy will work.",
    ]
    return "\n".join(lines)


def main():
    api_key = os.environ.get("GOLD_API_KEY")
    if not api_key:
        print("GOLD_API_KEY is missing.", file=sys.stderr)
        return 1
    try:
        days_back = int(os.environ.get("BACKTEST_DAYS", "400"))
    except ValueError:
        print("BACKTEST_DAYS must be a whole number.", file=sys.stderr)
        return 1
    try:
        series = fetch_daily_avg(api_key, days_back=days_back)
    except HistoricalDataError as exc:
        print(f"Historical data error: {exc}", file=sys.stderr)
        return 1
    today = datetime.now(timezone.utc).date()
    days = keep_trading_days(series, today)
    try:
        print(format_report(days))
    except ValueError as exc:
        print(f"Backtest error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
