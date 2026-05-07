import os
from datetime import datetime
import pytz

_FUSO = "America/Sao_Paulo"
_LOG_FILE = os.path.join(os.path.dirname(__file__), "logs.txt")
_MAX_LINHAS = 2000


def _agora() -> str:
    fuso = pytz.timezone(_FUSO)
    return datetime.now(fuso).strftime("%Y-%m-%d %H:%M:%S")


def _escrever(linha: str) -> None:
    try:
        with open(_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(linha + "\n")
        _rotacionar()
    except Exception:
        pass


def _rotacionar() -> None:
    try:
        with open(_LOG_FILE, "r", encoding="utf-8") as f:
            linhas = f.readlines()
        if len(linhas) > _MAX_LINHAS:
            with open(_LOG_FILE, "w", encoding="utf-8") as f:
                f.writelines(linhas[-_MAX_LINHAS:])
    except Exception:
        pass


def info(msg: str) -> None:
    linha = f"[{_agora()}] INFO  {msg}"
    print(linha)
    _escrever(linha)


def erro(msg: str) -> None:
    linha = f"[{_agora()}] ERRO  {msg}"
    print(linha)
    _escrever(linha)


def sinal(par: str, direcao: str, score: int, otc: bool, entrada: str) -> None:
    tipo = "OTC" if otc else "REG"
    linha = f"[{_agora()}] SINAL [{tipo}] {direcao} {par} score={score}/9 entrada={entrada}"
    print(linha)
    _escrever(linha)


def heartbeat(sinais: int, modo: str, score_min: int, pausado: bool) -> None:
    status = "PAUSADO" if pausado else "ONLINE"
    linha = (
        f"[{_agora()}] HEARTBEAT ══════════════════\n"
        f"  🟢 BOT {status} | Modo: {modo} | Score mín: {score_min}/9\n"
        f"  📊 Sinais enviados: {sinais}"
    )
    print(linha)
    _escrever(linha)


def reinicio(motivo: str) -> None:
    linha = f"[{_agora()}] REINICIO motivo={motivo}"
    print(linha)
    _escrever(linha)
