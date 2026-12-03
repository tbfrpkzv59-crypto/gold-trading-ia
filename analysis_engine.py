from indicators import calculate_sma, calculate_ema, calculate_rsi

def analyze_market(closes):
“””
Analyze closing prices and return a basic market assessment.
This is a research tool, not a guaranteed trading signal.
“””
if not closes or any(price <= 0 for price in closes):
return {
“status”: “invalid_data”,
“message”: “Closing prices must be positive.”
}

if len(closes) < 51:
    return {
        "status": "insufficient_data",
        "message": "At least 51 closing prices are required."
    }
sma_20 = calculate_sma(closes, 20)
sma_50 = calculate_sma(closes, 50)
ema_20 = calculate_ema(closes, 20)
rsi_14 = calculate_rsi(closes, 14)
if None in (sma_20, sma_50, ema_20, rsi_14):
    return {
        "status": "insufficient_data",
        "message": "Unable to calculate all indicators."
    }
if sma_20 > sma_50 and closes[-1] > ema_20 and 50 < rsi_14 < 70:
    assessment = "BULLISH"
elif sma_20 < sma_50 and closes[-1] < ema_20 and 30 < rsi_14 < 50:
    assessment = "BEARISH"
else:
    assessment = "NEUTRAL"
return {
    "status": "success",
    "market": "XAU/USD",
    "last_close": closes[-1],
    "sma_20": round(sma_20, 4),
    "sma_50": round(sma_50, 4),
    "ema_20": round(ema_20, 4),
    "rsi_14": round(rsi_14, 2),
    "assessment": assessment,
    "mode": "RESEARCH_ONLY"
}
