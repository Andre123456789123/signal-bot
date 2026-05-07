import threading
import time
import requests

SERVICOS = {
    "API Server": "http://localhost:80/api/healthz",
    "Dashboard": "http://localhost:80/",
}

INTERVALO_PING_SEGUNDOS = 30
_status: dict[str, bool] = {}


def _pingar_servico(nome: str, url: str) -> None:
    try:
        r = requests.get(url, timeout=5)
        ok = r.status_code < 500
        if not ok and _status.get(nome) is not False:
            print(f"[keepalive] ⚠️  {nome} respondeu com status {r.status_code}")
        elif ok and _status.get(nome) is False:
            print(f"[keepalive] ✅ {nome} voltou ao normal.")
        _status[nome] = ok
    except Exception as e:
        if _status.get(nome) is not False:
            print(f"[keepalive] ❌ {nome} inacessível: {e}")
        _status[nome] = False


def _loop() -> None:
    time.sleep(10)
    while True:
        for nome, url in SERVICOS.items():
            _pingar_servico(nome, url)
        time.sleep(INTERVALO_PING_SEGUNDOS)


def iniciar() -> None:
    t = threading.Thread(target=_loop, daemon=True, name="keepalive")
    t.start()
    print(f"[keepalive] ✅ Heartbeat iniciado — ping a cada {INTERVALO_PING_SEGUNDOS}s.")
