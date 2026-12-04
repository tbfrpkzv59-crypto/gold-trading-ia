import math
from indicators import calculate_sma, calculate_ema, calculate_rsi


def analyze_market(closes):
    if not isinstance(closes, (list, tuple)):
        return {
            "status": "invalid_data",
            "signal": "NEUTRAL",
            "assessment": "Invalid market data",
            "message": "Closing prices must be a list or tuple."
        }

    if len(closes) == 0:
        return {
            "status": "insufficient_data",
            "signal": "INSUFFICIENT_DATA",
            "assessment": "Insufficient data",
            "message": "No closing prices provided."
        }

    try:
        closes = [float(price) for price in closes]
    except (TypeError, ValueError):
        return {
            "status": "invalid_data",
            "signal": "NEUTRAL",
            "assessment": "Invalid market data",
            "message": "Closing prices must contain valid numbers."
        }

    if any(not math.isfinite(price) or price <= 0 for price in closes):
        return {
            "status": "invalid_data",
            "signal": "NEUTRAL",
            "assessment": "Invalid market data",
            "message": "Closing prices must be positive finite numbers."
        }

    if len(closes) < 51:
        return {
            "status": "insufficient_data",
            "signal": "INSUFFICIENT_DATA",
            "assessment": "Insufficient data",
            "message": "Need at least 51 closing prices."
        }

    sma20 = calculate_sma(closes, 20)
    sma50 = calculate_sma(closes, 50)
    ema20 = calculate_ema(closes, 20)
    rsi14 = calculate_rsi(closes, 14)

    if any(value is None for value in (sma20, sma50, ema20, rsi14)):
        return {
            "status": "insufficient_data",
            "signal": "INSUFFICIENT_DATA",
            "assessment": "Insufficient data",
            "message": "Indicators could not be calculated."
        }

    if sma20 > sma50 and closes[-1] > ema20 and rsi14 < 70:
        signal = "BULLISH"
        assessment = "Bullish trend"

    elif sma20 < sma50 and closes[-1] < ema20 and rsi14 > 30:
        signal = "BEARISH"
        assessment = "Bearish trend"

    else:
        signal = "No clear trend"
        assessment = "No clear trend"

    return {
        "status": "success",
        "signal": signal,
        "assessment": assessment,
        "sma20": sma20,
        "sma50": sma50,
        "ema20": ema20,
        "rsi14": rsi14
    }
