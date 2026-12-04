from indicators import calculate_sma, calculate_ema, calculate_rsi


def analyze_market(closes):
    if not isinstance(closes, (list, tuple)):
        return {
            "status": "invalid_data",
            "signal": "NEUTRAL",
            "message": "Closing prices must be a list or tuple."
        }

    if not closes:
        return {
            "status": "insufficient_data",
            "signal": "INSUFFICIENT_DATA",
            "message": "No closing prices provided."
        }

    try:
        closes = [float(price) for price in closes]
    except (TypeError, ValueError):
        return {
            "status": "invalid_data",
            "signal": "NEUTRAL",
            "message": "Closing prices must contain valid numbers."
        }

    if any(not __import__("math").isfinite(price) or price <= 0 for price in closes):
        return {
            "status": "invalid_data",
            "signal": "NEUTRAL",
            "message": "Closing prices must be positive finite numbers."
        }

    if len(closes) < 51:
        return {
            "status": "insufficient_data",
            "signal": "INSUFFICIENT_DATA",
            "message": "Need at least 51 closing prices."
        }

    sma20 = calculate_sma(closes, 20)
    sma50 = calculate_sma(closes, 50)
    ema20 = calculate_ema(closes, 20)
    rsi14 = calculate_rsi(closes, 14)

    if sma20 is None or sma50 is None or ema20 is None or rsi14 is None:
        return {
            "status": "insufficient_data",
            "signal": "INSUFFICIENT_DATA",
            "message": "Indicators could not be calculated."
        }

    if sma20 > sma50 and closes[-1] > ema20 and rsi14 < 70:
        signal = "BULLISH"
    elif sma20 < sma50 and closes[-1] < ema20 and rsi14 > 30:
        signal = "BEARISH"
    else:
        signal = "NEUTRAL"

    return {
        "status": "success",
        "signal": signal,
        "sma20": sma20,
        "sma50": sma50,
        "ema20": ema20,
        "rsi14": rsi14
    }
