import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://api.gold-api.com/ohlc/XAU"
DAY = 24 * 60 * 60


def fetch(api_key, start, end):
    params = urlencode({"startTimestamp": start, "endTimestamp": end})
    request = Request(
        f"{BASE_URL}?{params}",
        headers={
            "x-api-key": api_key,
            "Accept": "application/json",
            "User-Agent": "Gold-Trading-AI/1.0",
        },
        method="GET",
    )
    with urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode("utf-8"))
        limits = {
            name: value
            for name, value in response.headers.items()
            if any(word in name.lower()
                   for word in ("rate", "limit", "remaining", "quota", "retry"))
        }
    return data, limits


def main():
    api_key = os.environ.get("GOLD_API_KEY")
    if not api_key:
        print("GOLD_API_KEY is missing.", file=sys.stderr)
        return 1
    today = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    rows = []
    limits = {}
    print("TEST C: one request per completed UTC day (last 5 days)")
    for k in range(5, 0, -1):
        day_start = today - timedelta(days=k)
        start = int(day_start.timestamp())
        try:
            data, limits = fetch(api_key, start, start + DAY)
        except HTTPError as exc:
            print(f"  {day_start.date()} -> HTTP error {exc.code}")
            return 1
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            print(f"  {day_start.date()} -> error: {exc}")
            return 1
        rows.append((day_start.date(), data))
        print(
            f"  {day_start.date()}  O={data.get('open')}  H={data.get('high')}"
            f"  L={data.get('low')}  C={data.get('close')}"
            f"  start={data.get('startTimestamp')}  end={data.get('endTimestamp')}"
        )
        time.sleep(0.5)
    print("\nContinuity check (previous close vs next open):")
    for (d1, a), (d2, b) in zip(rows, rows[1:]):
        try:
            diff = b["open"] - a["close"]
            print(f"  {d1} close -> {d2} open: difference {diff:.2f}")
        except (KeyError, TypeError):
            print(f"  {d1} -> {d2}: cannot compare")
    print(f"\nRate-limit headers seen: {limits if limits else 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
