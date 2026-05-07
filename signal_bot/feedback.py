import json
import os
import requests
import threading
import time
from typing import Callable
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from telegram_bot import enviar_mensagem

_ultimo_update_id = 0
_lock = threading.Lock()

SETTINGS_FILE = os.path.join(os.path.dirname(__file__), "shared", "settings.json")
VALID_MODOS = {"regular": "REGULAR", "otc": "OTC", "ambos": "AMBOS"}


def _ler_settings() -> dict:
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                return json.load(f)
    except Exception:
        pass
    return {"score_minimo": 6, "modo": "AMBOS"}


def _salvar_settings(dados: dict) -> None:
    os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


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
    partes = texto.strip().lower().split()
    cmd = partes[0]
    args = partes[1:]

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
        cfg = _ler_settings()
        enviar_mensagem(
            f"📊 Estatísticas do Bot\n"
            f"🔔 Sinais gerados: {estatisticas['sinais']}\n"
            f"✅ Vitórias: {estatisticas['vitorias']}\n"
            f"❌ Derrotas: {estatisticas['derrotas']}\n"
            f"🎯 Taxa de acerto: {taxa:.1f}%\n\n"
            f"⚙️ Modo: {cfg.get('modo', 'AMBOS')}\n"
            f"📏 Score mínimo: {cfg.get('score_minimo', 6)}/9"
        )

    elif cmd == "/modo":
        if not args or args[0] not in VALID_MODOS:
            enviar_mensagem(
                "⚙️ Uso: /modo <opção>\n\n"
                "Opções disponíveis:\n"
                "/modo regular — apenas mercado aberto\n"
                "/modo otc — apenas pares OTC\n"
                "/modo ambos — regular + OTC"
            )
            return
        novo_modo = VALID_MODOS[args[0]]
        cfg = _ler_settings()
        cfg["modo"] = novo_modo
        _salvar_settings(cfg)
        emojis = {"REGULAR": "🌐", "OTC": "📌", "AMBOS": "⚡"}
        enviar_mensagem(
            f"{emojis[novo_modo]} Modo alterado para: {novo_modo}\n"
            f"✅ Aplicado no próximo scan."
        )
        print(f"[feedback] Modo alterado via Telegram: {novo_modo}")

    elif cmd == "/score":
        if not args:
            cfg = _ler_settings()
            enviar_mensagem(
                f"📏 Score mínimo atual: {cfg.get('score_minimo', 6)}/9\n\n"
                "Uso: /score <número>\n"
                "Exemplo: /score 7\n"
                "Valores aceitos: 1 a 9"
            )
            return
        try:
            val = int(args[0])
            if not 1 <= val <= 9:
                raise ValueError
        except ValueError:
            enviar_mensagem("❌ Valor inválido. Use um número de 1 a 9.\nExemplo: /score 7")
            return
        cfg = _ler_settings()
        cfg["score_minimo"] = val
        _salvar_settings(cfg)
        enviar_mensagem(
            f"📏 Score mínimo alterado para: {val}/9\n"
            f"✅ Aplicado no próximo scan."
        )
        print(f"[feedback] Score mínimo alterado via Telegram: {val}")

    elif cmd in ("/ajuda", "/help", "/start"):
        enviar_mensagem(
            "🤖 Comandos disponíveis:\n\n"
            "/ganhou — registrar vitória\n"
            "/perdeu — registrar derrota\n"
            "/stats — ver estatísticas e configurações\n"
            "/modo <regular|otc|ambos> — trocar modo de mercado\n"
            "/score <1-9> — alterar score mínimo\n"
            "/ajuda — exibir esta mensagem"
        )


def _loop_feedback(estatisticas: dict, risco, salvar_stats: Callable) -> None:
    global _ultimo_update_id
    print("[feedback] 🎮 Sistema de feedback ativado. Aguardando /ganhou, /perdeu e /stats.")
    while True:
        try:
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
        except Exception as e:
            print(f"[feedback] Erro no loop: {e}")
        time.sleep(2)


def iniciar_feedback(estatisticas: dict, risco, salvar_stats: Callable) -> None:
    thread = threading.Thread(
        target=_loop_feedback,
        args=(estatisticas, risco, salvar_stats),
        daemon=True
    )
    thread.start()
