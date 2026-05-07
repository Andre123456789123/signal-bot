from indicators import obter_indicadores
from config import EMA_RAPIDA, EMA_LENTA, RSI_PERIODO
from market_hours import score_minimo
import pandas as pd


def analisar(df: pd.DataFrame) -> dict | None:
    ind = obter_indicadores(df, EMA_RAPIDA, EMA_LENTA, RSI_PERIODO)

    ema_rapida = ind["ema_rapida"]
    ema_lenta = ind["ema_lenta"]
    rsi = ind["rsi"]
    abertura = ind["abertura"]
    fechamento = ind["fechamento"]

    score = 0
    direcao = None

    vela_alta = fechamento > abertura
    vela_baixa = fechamento < abertura
    tendencia_alta = ema_rapida > ema_lenta
    tendencia_baixa = ema_rapida < ema_lenta
    rsi_acima = rsi > 50
    rsi_abaixo = rsi < 50

    if tendencia_alta:
        score += 3
        direcao = "CALL"
    elif tendencia_baixa:
        score += 3
        direcao = "PUT"

    if direcao == "CALL" and rsi_acima:
        score += 3
    elif direcao == "PUT" and rsi_abaixo:
        score += 3

    if direcao == "CALL" and vela_alta:
        score += 3
    elif direcao == "PUT" and vela_baixa:
        score += 3

    minimo = score_minimo()
    if score < minimo or direcao is None:
        return None

    return {
        "direcao": direcao,
        "score": score,
        "rsi": round(rsi, 2),
        "ema_rapida": round(ema_rapida, 5),
        "ema_lenta": round(ema_lenta, 5),
    }
