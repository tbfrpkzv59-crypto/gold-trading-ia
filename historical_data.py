import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
API_URL = "https://api.gold-api.com/ohlc/XAU"
def get_historical_gold_data():
    api_key = os.environ.get("GOLD_API_KEY")
    if not api_key:
        raise RuntimeError("GOLD_API_KEY is not configured.")
    end_timestamp = int(time.time())
    start_timestamp = end_timestamp - (365 * 24 * 60 * 60)
    params = urlencode({
        "startTimestamp": start_timestamp,
        "endTimestamp": end_timestamp,
    })
    request = Request(
        f"{API_URL}?{params}",
        headers={
            "x-api-key": api_key,
            "User-Agent": "Gold-Trading-AI/1.0",
        },
        method="GET",
    )
    try:
        with urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise RuntimeError(
                "API authentication failed. Check the GOLD_API_KEY secret."
            ) from exc
        raise RuntimeError(
            f"Gold API returned HTTP {exc.code}."
        ) from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(
            "Could not connect to the historical gold API."
        ) from exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise RuntimeError(
            "The historical API returned invalid JSON."
        ) from exc
    required_fields = ("open", "high", "low", "close")
    if not isinstance(data, dict):
        raise RuntimeError("Unexpected historical API response format.")
    for field in required_fields:
        value = data.get(field)
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or value <= 0
        ):
            raise RuntimeError(
                f"Historical API response has an invalid {field} value."
            )
    if data["high"] < max(data["open"], data["close"], data["low"]):
        raise RuntimeError("Historical API returned inconsistent high values.")
    if data["low"] > min(data["open"], data["close"], data["high"]):
        raise RuntimeError("Historical API returned inconsistent low values.")
    return data
if __name__ == "__main__":
    try:
        result = get_historical_gold_data()
        print("Historical gold data: SUCCESS")
        print(f"Open:  ${result['open']:.2f}")
        print(f"High:  ${result['high']:.2f}")
        print(f"Low:   ${result['low']:.2f}")
        print(f"Close: ${result['close']:.2f}")
        print(f"Start timestamp: {result['startTimestamp']}")
        print(f"End timestamp:   {result['endTimestamp']}")
    except RuntimeError as exc:
        print(f"Historical data error: {exc}")
        raise SystemExit(1)
