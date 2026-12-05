import json
import os
import sys
import time
from datetime import datetime, timedelta
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

URL = "https://api.gold-api.com/history"
DAY = 24 * 60 * 60
DAYS_BACK = 400


def main():
    api_key = os.environ.get("GOLD_API_KEY")
    if not api_key:
        print("GOLD_API_KEY is missing.", file=sys.stderr)
        return 1
    end = int(time.time())
    params = urlencode({
        "symbol": "XAU",
        "startTimestamp": end - DAYS_BACK * DAY,
        "endTimestamp": end,
        "groupBy": "day",
        "aggregation": "avg",
        "orderBy": "asc",
    })
    request = Request(
        f"{URL}?{params}",
        headers={
            "x-api-key": api_key,
            "Accept": "application/json",
            "User-Agent": "Gold-Trading-AI/1.0",
        },
        method="GET",
    )
    print("TEST E: ONE request, groupBy=day, aggregation=avg, 400 days")
    try:
        with urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
    except HTTPError as exc:
        print(f"HTTP error {exc.code}")
        print("Body:", exc.read().decode("utf-8", errors="replace")[:500])
        for name, value in exc.headers.items():
            if any(w in name.lower() for w in ("rate", "limit", "retry", "remaining", "reset")):
                print(f"Header {name}: {value}")
        return 1
    except (URLError, TimeoutError) as exc:
        print(f"Network error: {exc}")
        return 1
    try:
        rows = json.loads(body)
    except json.JSONDecodeError:
        print("Response is not valid JSON:", body[:300])
        return 1
    if not isinstance(rows, list) or not rows:
        print("Unexpected response:", body[:300])
        return 1
    print(f"Rows returned: {len(rows)}")
    print(f"Fields in first row: {list(rows[0].keys())}")
    for row in rows[:3] + rows[-3:]:
        print(f"  {row}")
    value_key = next((k for k in rows[0] if k.endswith("_price")), None)
    if value_key is None:
        print("No *_price field found.")
        return 1
    days = []
    for row in rows:
        days.append((datetime.strptime(row["day"], "%Y-%m-%d %H:%M:%S").date(),
                     float(row[value_key])))
    weekend = [d for d, _ in days if d.weekday() >= 5]
    same_as_previous = sum(
        1 for (_, a), (_, b) in zip(days, days[1:]) if a == b
    )
    have = {d for d, _ in days}
    first, last = days[0][0], days[-1][0]
    missing_weekdays = []
    d = first
    while d <= last:
        if d.weekday() < 5 and d not in have:
            missing_weekdays.append(str(d))
        d += timedelta(days=1)
    print(f"\nFirst day: {first}  Last day: {last}")
    print(f"Weekend rows (Sat/Sun): {len(weekend)}")
    print(f"Rows with the same value as the previous row: {same_as_previous}")
    print(f"Missing weekdays: {len(missing_weekdays)} {missing_weekdays[:10]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
