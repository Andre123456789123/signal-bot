from datetime import datetime
import pytz
from config import FUSO_HORARIO, OTC_FORCAR


def modo_atual() -> str:
    """
    Retorna 'OTC', 'REGULAR' ou 'AMBOS'.
    - Fins de semana → apenas OTC
    - Dias úteis → ambos (regular + OTC)
    - OTC_FORCAR=True → apenas OTC independente do dia
    """
    if OTC_FORCAR:
        return "OTC"

    fuso = pytz.timezone(FUSO_HORARIO)
    agora = datetime.now(fuso)
    dia_semana = agora.weekday()

    if dia_semana >= 5:
        return "OTC"

    return "AMBOS"


def e_fim_de_semana() -> bool:
    fuso = pytz.timezone(FUSO_HORARIO)
    return datetime.now(fuso).weekday() >= 5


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
