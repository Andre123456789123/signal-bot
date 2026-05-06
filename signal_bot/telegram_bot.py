import requests
from datetime import datetime
import pytz
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, FUSO_HORARIO


def hora_sao_paulo() -> str:
    fuso = pytz.timezone(FUSO_HORARIO)
    return datetime.now(fuso).strftime("%H:%M")


def testar_conexao() -> bool:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": (
            "✅ Bot de sinais conectado!\n"
            "📊 Monitorando pares forex no M1.\n"
            "🕐 Fuso horário: Horário de Brasília (BRT)"
        ),
    }
    try:
        resposta = requests.post(url, json=payload, timeout=10)
        if resposta.status_code == 200:
            print("[telegram] ✅ Conexão OK — bot enviando mensagens com sucesso.")
            return True
        else:
            dados = resposta.json()
            print(f"[telegram] ❌ Erro: {dados.get('description', resposta.text)}")
            return False
    except Exception as e:
        print(f"[telegram] ❌ Erro de conexão: {e}")
        return False


def enviar_sinal(par: str, direcao: str, score: int) -> bool:
    emoji = "🟢" if direcao == "CALL" else "🔴"
    seta = "🔼 CALL" if direcao == "CALL" else "🔽 PUT"
    simbolo = par.replace("/", "")
    agora = hora_sao_paulo()

    mensagem = (
        f"{emoji} {seta} — {simbolo}\n"
        f"⏰ Entrar às: {agora} (Horário de Brasília)\n"
        f"📊 M1\n"
        f"💡 Score: {score}/9\n"
        f"🌐 Mercado Aberto"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": mensagem,
        "parse_mode": "HTML",
    }

    try:
        resposta = requests.post(url, json=payload, timeout=10)
        if resposta.status_code == 200:
            print(f"[telegram] ✅ Sinal enviado: {direcao} {par} score={score}")
            return True
        else:
            dados = resposta.json()
            print(f"[telegram] ❌ Falha ao enviar: {dados.get('description', resposta.text)}")
            return False
    except Exception as e:
        print(f"[telegram] ❌ Erro: {e}")
        return False


def enviar_mensagem(texto: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": texto}
    try:
        resposta = requests.post(url, json=payload, timeout=10)
        if resposta.status_code != 200:
            dados = resposta.json()
            print(f"[telegram] ❌ Erro ao enviar mensagem: {dados.get('description', resposta.text)}")
    except Exception as e:
        print(f"[telegram] ❌ Erro: {e}")
