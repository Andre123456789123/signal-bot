import pandas as pd


def calcular_ema(serie: pd.Series, periodo: int) -> pd.Series:
    return serie.ewm(span=periodo, adjust=False).mean()


def calcular_rsi(serie: pd.Series, periodo: int = 14) -> pd.Series:
    delta = serie.diff()
    ganho = delta.clip(lower=0)
    perda = -delta.clip(upper=0)
    media_ganho = ganho.ewm(com=periodo - 1, adjust=False).mean()
    media_perda = perda.ewm(com=periodo - 1, adjust=False).mean()
    rs = media_ganho / media_perda
    rsi = 100 - (100 / (1 + rs))
    return rsi


def obter_indicadores(df: pd.DataFrame, ema_rapida: int, ema_lenta: int, rsi_periodo: int) -> dict:
    fechamento = df["close"]
    ema9 = calcular_ema(fechamento, ema_rapida)
    ema21 = calcular_ema(fechamento, ema_lenta)
    rsi = calcular_rsi(fechamento, rsi_periodo)

    return {
        "ema_rapida": ema9.iloc[-1],
        "ema_lenta": ema21.iloc[-1],
        "rsi": rsi.iloc[-1],
        "abertura": df["open"].iloc[-1],
        "fechamento": fechamento.iloc[-1],
    }
