import requests
import pandas as pd
from config import TWELVE_DATA_API_KEY, INTERVALO, OUTPUTSIZE


def buscar_candles(par: str) -> pd.DataFrame | None:
    url = "https://api.twelvedata.com/time_series"
    params = {
        "symbol": par,
        "interval": INTERVALO,
        "outputsize": OUTPUTSIZE,
        "apikey": TWELVE_DATA_API_KEY,
        "format": "JSON",
    }
    try:
        resposta = requests.get(url, params=params, timeout=10)
        dados = resposta.json()

        if "values" not in dados:
            print(f"[dados] Sem valores para {par}: {dados.get('message', 'erro desconhecido')}")
            return None

        df = pd.DataFrame(dados["values"])
        df = df.rename(columns={"datetime": "hora"})
        for col in ["open", "high", "low", "close"]:
            df[col] = pd.to_numeric(df[col])
        df = df.sort_values("hora").reset_index(drop=True)
        return df

    except Exception as e:
        print(f"[dados] Erro ao buscar {par}: {e}")
        return None
