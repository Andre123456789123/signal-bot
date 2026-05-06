from indicators import get_indicators
from config import EMA_FAST, EMA_SLOW, RSI_PERIOD, MIN_SCORE
import pandas as pd


def analyze(df: pd.DataFrame) -> dict | None:
    ind = get_indicators(df, EMA_FAST, EMA_SLOW, RSI_PERIOD)

    ema_fast = ind["ema_fast"]
    ema_slow = ind["ema_slow"]
    rsi = ind["rsi"]
    open_price = ind["open"]
    close_price = ind["close"]

    score = 0
    direction = None

    bullish_candle = close_price > open_price
    bearish_candle = close_price < open_price
    trend_up = ema_fast > ema_slow
    trend_down = ema_fast < ema_slow
    rsi_up = rsi > 50
    rsi_down = rsi < 50

    if trend_up and trend_down is False:
        score += 3
        direction = "CALL"
    elif trend_down and trend_up is False:
        score += 3
        direction = "PUT"

    if direction == "CALL" and rsi_up:
        score += 3
    elif direction == "PUT" and rsi_down:
        score += 3

    if direction == "CALL" and bullish_candle:
        score += 3
    elif direction == "PUT" and bearish_candle:
        score += 3

    if score < MIN_SCORE or direction is None:
        return None

    return {
        "direction": direction,
        "score": score,
        "rsi": round(rsi, 2),
        "ema_fast": round(ema_fast, 5),
        "ema_slow": round(ema_slow, 5),
    }
