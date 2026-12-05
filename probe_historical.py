import json
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://api.gold-api.com/ohlc/XAU"


def call(url, api_key):
    request = Request(
        url,
        headers={
            "x-api-key": api_key,
            "Accept": "application/json",
            "User-Agent": "Gold-Trading-AI/1.0",
        },
        method="GET",
    )
    try:
        with urlopen(request, timeout=20) as response:
            status = response.status
            body = response.read().decode("utf-8")
    except HTTPError as exc:
        status = exc.code
        body = exc.read().decode("utf-8", errors="replace")
    except (URLError, TimeoutError) as exc:
        print(f"  Network error: {exc}")
        return
    print(f"  HTTP status: {status}")
    print(f"  Body length: {len(body)} characters")
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        print("  Body is NOT valid JSON. First 300 characters:")
        print("  " + body[:300])
        return
    print(f"  JSON top-level type: {type(data).__name__}")
    if isinstance(data, dict):
        print(f"  Keys: {list(data.keys())}")
        for key, value in data.items():
            if isinstance(value, list):
                print(f"  '{key}' is a LIST with {len(value)} items")
    elif isinstance(data, list):
        print(f"  List length: {len(data)}")
    print("  First 500 characters of the body:")
    print("  " + body[:500])


def main():
    api_key = os.environ.get("GOLD_API_KEY")
    if not api_key:
        print("GOLD_API_KEY is missing.", file=sys.stderr)
        return 1
    end = int(time.time())
    start = end - 30 * 24 * 60 * 60
    params = urlencode({"startTimestamp": start, "endTimestamp": end})
    print("TEST A: 30-day range with timestamps")
    call(f"{BASE_URL}?{params}", api_key)
    print("\nTEST B: no parameters")
    call(BASE_URL, api_key)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
