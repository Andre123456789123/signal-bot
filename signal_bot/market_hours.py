import json
import os
from datetime import datetime
import pytz
from config import FUSO_HORARIO, OTC_FORCAR

SETTINGS_FILE = os.path.join(os.path.dirname(__file__), "shared", "settings.json")


def ler_settings() -> dict:
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                return json.load(f)
    except Exception:
        pass
    return {"score_minimo": 6, "modo": "AMBOS"}


def modo_atual() -> str:
    """
    Retorna 'OTC', 'REGULAR' ou 'AMBOS'.
    Prioridade: OTC_FORCAR > settings.json > detecção automática de fim de semana.
    """
    if OTC_FORCAR:
        return "OTC"

    settings = ler_settings()
    modo_config = settings.get("modo", "AMBOS")

    fuso = pytz.timezone(FUSO_HORARIO)
    dia_semana = datetime.now(fuso).weekday()
    fim_de_semana = dia_semana >= 5

    if fim_de_semana and modo_config == "REGULAR":
        return "OTC"

    return modo_config


def e_fim_de_semana() -> bool:
    fuso = pytz.timezone(FUSO_HORARIO)
    return datetime.now(fuso).weekday() >= 5


def score_minimo() -> int:
    return int(ler_settings().get("score_minimo", 6))


def pares_ativos(pares_regular: list, pares_otc: list) -> tuple[list, list]:
    """
    Retorna (pares_regulares_ativos, pares_otc_ativos) conforme o modo atual.
    """
    modo = modo_atual()
    if modo == "OTC":
        return [], pares_otc
    if modo == "REGULAR":
        return pares_regular, []
    return pares_regular, pares_otc
