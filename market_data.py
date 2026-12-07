import json
import sys
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
PRICE_URL = "https://api.gold-api.com/price/XAU"
def get_gold_price():
    """Fetch the latest available gold spot price in USD."""
    request = Request(
        PRICE_URL,
        headers={"User-Agent": "Gold-Trading-AI/1.0"},
        method="GET",
    )
    try:
        with urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise RuntimeError(
            f"Gold price API returned HTTP {exc.code}."
        ) from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(
            "Could not connect to the gold price API."
        ) from exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise RuntimeError(
            "The gold price API returned invalid JSON."
        ) from exc
    price = data.get("price")
    updated_at = data.get("updatedAt")
    if not isinstance(price, (int, float)) or isinstance(price, bool):
        raise RuntimeError("The API response does not contain a valid price.")
    if price <= 0:
        raise RuntimeError("The API returned a non-positive gold price.")
    if not isinstance(updated_at, str):
        raise RuntimeError("The API response does not contain an update timestamp.")
    try:
        timestamp = datetime.fromisoformat(
            updated_at.replace("Z", "+00:00")
        )
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise RuntimeError("The API returned an invalid timestamp.") from exc
    age_seconds = (
        datetime.now(timezone.utc)
        - timestamp.astimezone(timezone.utc)
    ).total_seconds()
    if age_seconds < -60:
        raise RuntimeError("The API returned a future update timestamp.")
    if age_seconds > 180:
        raise RuntimeError(
            f"Gold price data is stale ({int(age_seconds)} seconds old)."
        )
    return {
        "symbol": "XAU/USD",
        "price": float(price),
        "updated_at": updated_at,
        "age_seconds": max(0, int(age_seconds)),
        "source": "Gold API",
    }
if __name__ == "__main__":
    try:
        gold = get_gold_price()
        print(f"Market: {gold['symbol']}")
        print(f"Gold price: ${gold['price']:.2f} per troy ounce")
        print(f"Last updated: {gold['updated_at']}")
        print(f"Data age: {gold['age_seconds']} seconds")
        print(f"Source: {gold['source']}")
    except RuntimeError as exc:
        print(f"Market data error: {exc}", file=sys.stderr)
        sys.exit(1)
