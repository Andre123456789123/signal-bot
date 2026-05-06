import requests
import threading
import time
from typing import Callable
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from telegram_bot import enviar_mensagem

_ultimo_update_id = 0
_lock = threading.Lock()


def _buscar_updates() -> list:
    global _ultimo_update_id
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    params = {"offset": _ultimo_update_id + 1, "timeout": 10}
    try:
        resposta = requests.get(url, params=params, timeout=15)
        dados = resposta.json()
        if dados.get("ok"):
            return dados.get("result", [])
    except Exception as e:
        print(f"[feedback] Erro ao buscar updates: {e}")
    return []


def _processar_comando(texto: str, estatisticas: dict, risco, salvar_stats: Callable) -> None:
    cmd = texto.strip().lower().split()[0]

    if cmd in ("/ganhou", "/win"):
        with _lock:
            estatisticas["vitorias"] += 1
        risco.registrar_vitoria()
        total = estatisticas["vitorias"] + estatisticas["derrotas"]
        taxa = (estatisticas["vitorias"] / total * 100) if total > 0 else 0.0
        salvar_stats()
        enviar_mensagem(
            f"✅ Vitória registrada!\n"
            f"📊 Resultado: {estatisticas['vitorias']}V / {estatisticas['derrotas']}D\n"
            f"🎯 Taxa de acerto: {taxa:.1f}%"
        )
        print(f"[feedback] ✅ Vitória | {estatisticas['vitorias']}V/{estatisticas['derrotas']}D | {taxa:.1f}%")

    elif cmd in ("/perdeu", "/loss"):
        with _lock:
            estatisticas["derrotas"] += 1
        risco.registrar_perda()
        total = estatisticas["vitorias"] + estatisticas["derrotas"]
        taxa = (estatisticas["vitorias"] / total * 100) if total > 0 else 0.0
        salvar_stats()
        enviar_mensagem(
            f"❌ Derrota registrada.\n"
            f"📊 Resultado: {estatisticas['vitorias']}V / {estatisticas['derrotas']}D\n"
            f"🎯 Taxa de acerto: {taxa:.1f}%"
        )
        print(f"[feedback] ❌ Derrota | {estatisticas['vitorias']}V/{estatisticas['derrotas']}D | {taxa:.1f}%")

    elif cmd in ("/stats", "/resultado"):
        total = estatisticas["vitorias"] + estatisticas["derrotas"]
        taxa = (estatisticas["vitorias"] / total * 100) if total > 0 else 0.0
        enviar_mensagem(
            f"📊 Estatísticas do Bot\n"
            f"🔔 Sinais gerados: {estatisticas['sinais']}\n"
            f"✅ Vitórias: {estatisticas['vitorias']}\n"
            f"❌ Derrotas: {estatisticas['derrotas']}\n"
            f"🎯 Taxa de acerto: {taxa:.1f}%"
        )

    elif cmd in ("/ajuda", "/help", "/start"):
        enviar_mensagem(
            "🤖 Comandos disponíveis:\n\n"
            "/ganhou — registrar vitória\n"
            "/perdeu — registrar derrota\n"
            "/stats — ver estatísticas\n"
            "/ajuda — exibir esta mensagem"
        )


def _loop_feedback(estatisticas: dict, risco, salvar_stats: Callable) -> None:
    global _ultimo_update_id
    print("[feedback] 🎮 Sistema de feedback ativado. Aguardando /ganhou, /perdeu e /stats.")
    while True:
        updates = _buscar_updates()
        for update in updates:
            _ultimo_update_id = update["update_id"]
            mensagem = update.get("message") or update.get("channel_post")
            if not mensagem:
                continue
            texto = mensagem.get("text", "")
            chat_id = str(mensagem.get("chat", {}).get("id", ""))
            if texto.startswith("/") and chat_id == str(TELEGRAM_CHAT_ID).strip():
                _processar_comando(texto, estatisticas, risco, salvar_stats)
        time.sleep(2)


def iniciar_feedback(estatisticas: dict, risco, salvar_stats: Callable) -> None:
    thread = threading.Thread(
        target=_loop_feedback,
        args=(estatisticas, risco, salvar_stats),
        daemon=True
    )
    thread.start()
