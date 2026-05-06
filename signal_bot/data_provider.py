import requests
import pandas as pd
from config import TWELVE_DATA_API_KEY, INTERVAL, OUTPUTSIZE


def fetch_candles(pair: str) -> pd.DataFrame | None:
    symbol = pair.replace("/", "")
    url = "https://api.twelvedata.com/time_series"
    params = {
        "symbol": pair,
        "interval": INTERVAL,
        "outputsize": OUTPUTSIZE,
        "apikey": TWELVE_DATA_API_KEY,
        "format": "JSON",
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if "values" not in data:
            print(f"[data_provider] No values for {pair}: {data.get('message', 'unknown error')}")
            return None

        df = pd.DataFrame(data["values"])
        df = df.rename(columns={"datetime": "time"})
        for col in ["open", "high", "low", "close"]:
            df[col] = pd.to_numeric(df[col])
        df = df.sort_values("time").reset_index(drop=True)
        return df

    except Exception as e:
        print(f"[data_provider] Error fetching {pair}: {e}")
        return None
