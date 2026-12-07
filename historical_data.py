import json
import math
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HISTORY_URL = "https://api.gold-api.com/history"
DAY_SECONDS = 24 * 60 * 60
MIN_PRICES = 51  # needed by analyze_market()


class HistoricalDataError(Exception):
    """Raised when historical data cannot be fetched or is invalid."""


def parse_daily_rows(rows):
    """Validate raw API rows. Returns a sorted list of (date, avg_price)."""
    if not isinstance(rows, list) or not rows:
        raise HistoricalDataError("Response is not a non-empty list.")
    seen = set()
    series = []
    for row in rows:
        try:
            day = datetime.strptime(row["day"], "%Y-%m-%d %H:%M:%S").date()
            price = float(row["avg_price"])
        except (KeyError, TypeError, ValueError) as exc:
            raise HistoricalDataError(f"Bad row: {row!r}") from exc
        if not math.isfinite(price) or price <= 0:
            raise HistoricalDataError(f"Invalid price in row: {row!r}")
        if day in seen:
            raise HistoricalDataError(f"Duplicate day: {day}")
        seen.add(day)
        series.append((day, price))
    series.sort()
    return series


def keep_trading_days(series, today):
    """Drop Saturdays, Sundays (UTC) and today's incomplete day."""
    return [(d, p) for d, p in series if d.weekday() < 5 and d < today]


def fetch_daily_avg(api_key, days_back=400, now=None):
    """One request to /history. Returns the validated daily average series."""
    end = int(now if now is not None else time.time())
    params = urlencode({
        "symbol": "XAU",
        "startTimestamp": end - days_back * DAY_SECONDS,
        "endTimestamp": end,
        "groupBy": "day",
        "aggregation": "avg",
        "orderBy": "asc",
    })
    request = Request(
        f"{HISTORY_URL}?{params}",
        headers={
            "x-api-key": api_key,
            "Accept": "application/json",
            "User-Agent": "Gold-Trading-AI/1.0",
        },
        method="GET",
    )
    try:
        with urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
    except HTTPError as exc:
        raise HistoricalDataError(f"HTTP error {exc.code}") from exc
    except (URLError, TimeoutError) as exc:
        raise HistoricalDataError(f"Network error: {exc}") from exc
    try:
        rows = json.loads(body)
    except json.JSONDecodeError as exc:
        raise HistoricalDataError("Response is not valid JSON.") from exc
    return parse_daily_rows(rows)


def main():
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
    days = keep_trading_days(series, today)
    print("Series type: DAILY AVERAGE price (not the daily close)")
    print(f"Raw rows: {len(series)}  Trading days kept: {len(days)}")
    print(f"First: {days[0][0]} {days[0][1]:.2f}  Last: {days[-1][0]} {days[-1][1]:.2f}")
    if len(days) < MIN_PRICES:
        print(f"Not enough data: need {MIN_PRICES}, got {len(days)}.", file=sys.stderr)
        return 1
    print("Historical data check: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
