import json
import os
import sys
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
API_URL = "https://api.gold-api.com/ohlc/XAU"
DAYS = 365
TIMEOUT = 20
def fetch_historical_gold_data():
    api_key = os.environ.get("GOLD_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GOLD_API_KEY is missing from the environment."
        )
    end_timestamp = int(time.time())
    start_timestamp = end_timestamp - DAYS * 24 * 60 * 60
    params = urlencode({
        "startTimestamp": start_timestamp,
        "endTimestamp": end_timestamp,
    })
    request = Request(
        f"{API_URL}?{params}",
        headers={
            "x-api-key": api_key,
            "Accept": "application/json",
            "User-Agent": "Gold-Trading-AI/1.0",
        },
        method="GET",
    )
    try:
        with urlopen(request, timeout=TIMEOUT) as response:
            raw_data = response.read().decode("utf-8")
            data = json.loads(raw_data)
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise RuntimeError(
                "Authentication failed. Check GOLD_API_KEY "
                "and API access permissions."
            ) from exc
        raise RuntimeError(
            f"Gold API returned HTTP {exc.code}."
        ) from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(
            "Could not connect to the Gold API."
        ) from exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise RuntimeError(
            "The API returned invalid JSON."
        ) from exc
    if not isinstance(data, dict):
        raise RuntimeError(
            "Unexpected response: expected a JSON object."
        )
    required_fields = ("open", "high", "low", "close")
    for field in required_fields:
        value = data.get(field)
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or value <= 0
        ):
            raise RuntimeError(
                f"Missing or invalid OHLC field: {field}."
            )
    if data["high"] < max(
        data["open"], data["close"], data["low"]
    ):
        raise RuntimeError(
            "Invalid OHLC data: high is inconsistent."
        )
    if data["low"] > min(
        data["open"], data["close"], data["high"]
    ):
        raise RuntimeError(
            "Invalid OHLC data: low is inconsistent."
        )
    return {
        "open": float(data["open"]),
        "high": float(data["high"]),
        "low": float(data["low"]),
        "close": float(data["close"]),
        "startTimestamp": data.get("startTimestamp"),
        "endTimestamp": data.get("endTimestamp"),
    }
def main():
    try:
        result = fetch_historical_gold_data()
        print("Historical API request: SUCCESS")
        print(f"Open:  ${result['open']:.2f}")
        print(f"High:  ${result['high']:.2f}")
        print(f"Low:   ${result['low']:.2f}")
        print(f"Close: ${result['close']:.2f}")
        print(f"Start timestamp: {result['startTimestamp']}")
        print(f"End timestamp:   {result['endTimestamp']}")
        print(
            "\nNOTE: This response contains one OHLC object. "
            "It does not prove that daily historical candles "
            "were returned."
        )
    except RuntimeError as exc:
        print(f"Historical data error: {exc}", file=sys.stderr)
        return 1
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
