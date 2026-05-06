import pandas as pd


def calculate_ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()


def calculate_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=period - 1, adjust=False).mean()
    avg_loss = loss.ewm(com=period - 1, adjust=False).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def get_indicators(df: pd.DataFrame, ema_fast: int, ema_slow: int, rsi_period: int) -> dict:
    close = df["close"]
    ema9 = calculate_ema(close, ema_fast)
    ema21 = calculate_ema(close, ema_slow)
    rsi = calculate_rsi(close, rsi_period)

    return {
        "ema_fast": ema9.iloc[-1],
        "ema_slow": ema21.iloc[-1],
        "rsi": rsi.iloc[-1],
        "open": df["open"].iloc[-1],
        "close": close.iloc[-1],
    }
