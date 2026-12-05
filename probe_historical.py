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
DAYS_BACK = 45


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
        return json.loads(response.read().decode("utf-8"))


def check(d):
    try:
        o, h, l, c = (d[k] for k in ("open", "high", "low", "close"))
    except (KeyError, TypeError):
        return "MISSING FIELDS"
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0
           for v in (o, h, l, c)):
        return "INVALID NUMBER"
    if h < max(o, c, l) or l > min(o, c, h):
        return "INCONSISTENT OHLC"
    if o == h == l == c:
        return "FLAT (no movement)"
    return ""


def main():
    api_key = os.environ.get("GOLD_API_KEY")
    if not api_key:
        print("GOLD_API_KEY is missing.", file=sys.stderr)
        return 1
    today = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    ok = errors = flagged = 0
    print(f"TEST D: {DAYS_BACK} completed UTC days, one request each")
    for k in range(DAYS_BACK, 0, -1):
        day = today - timedelta(days=k)
        start = int(day.timestamp())
        label = f"{day.date()} {day.strftime('%a')}"
        try:
            data = fetch(api_key, start, start + DAY)
        except HTTPError as exc:
            errors += 1
            print(f"  {label}  HTTP {exc.code}  Retry-After={exc.headers.get('Retry-After')}")
            if exc.code == 429:
                print("  Rate limit hit. Stopping.")
                break
            continue
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            errors += 1
            print(f"  {label}  error: {exc}")
            continue
        problem = check(data)
        ok += 1
        if problem:
            flagged += 1
        print(
            f"  {label}  O={data.get('open')} H={data.get('high')}"
            f" L={data.get('low')} C={data.get('close')}  {problem}"
        )
        time.sleep(0.4)
    print(f"\nSummary: ok={ok} errors={errors} flagged={flagged}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
