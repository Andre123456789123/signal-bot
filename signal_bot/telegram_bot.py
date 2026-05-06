import requests
from datetime import datetime, timedelta
import pytz
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, FUSO_HORARIO

_chat_id_ativo = TELEGRAM_CHAT_ID


def hora_entrada_sao_paulo() -> str:
    fuso = pytz.timezone(FUSO_HORARIO)
    agora = datetime.now(fuso)
    entrada = agora + timedelta(minutes=1)
    return entrada.strftime("%H:%M")


def hora_sao_paulo() -> str:
    fuso = pytz.timezone(FUSO_HORARIO)
    return datetime.now(fuso).strftime("%H:%M:%S")


def detectar_chat_id() -> None:
    global _chat_id_ativo
    candidatos = [
        TELEGRAM_CHAT_ID,
        f"-100{TELEGRAM_CHAT_ID.lstrip('-')}",
    ]
    for candidato in candidatos:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {"chat_id": candidato, "text": "🔍 Testando conexão..."}
        try:
            resposta = requests.post(url, json=payload, timeout=10)
            if resposta.status_code == 200:
                _chat_id_ativo = candidato
                print(f"[telegram] ✅ Chat ID funcionando: {candidato}")
                return
        except Exception:
            pass
    print(f"[telegram] ❌ Nenhum formato de Chat ID funcionou.")


def testar_conexao() -> bool:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": _chat_id_ativo, "text": "🔍 verificando..."}
    try:
        resposta = requests.post(url, json=payload, timeout=10)
        if resposta.status_code == 200:
            print("[telegram] ✅ Conexão OK.")
            return True
        dados = resposta.json()
        print(f"[telegram] ❌ Erro: {dados.get('description', resposta.text)}")
        return False
    except Exception as e:
        print(f"[telegram] ❌ Erro de conexão: {e}")
        return False


def enviar_sinal(par: str, direcao: str, score: int, otc: bool = False) -> bool:
    emoji = "🟢" if direcao == "CALL" else "🔴"
    seta = "🔼 CALL" if direcao == "CALL" else "🔽 PUT"
    simbolo = par.replace("/", "").replace("-", " ")
    entrada = hora_entrada_sao_paulo()
    tipo_mercado = "OTC" if otc else "Mercado Aberto"
    tipo_linha = "📌 OTC" if otc else "🌐 Mercado Aberto"

    mensagem = (
        f"{emoji} {seta} — {simbolo}\n"
        f"⏰ Entrar às: {entrada} (Horário de Brasília)\n"
        f"📊 M1\n"
        f"💡 Score: {score}/9\n"
        f"{tipo_linha}"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": _chat_id_ativo,
        "text": mensagem,
        "parse_mode": "HTML",
    }

    try:
        resposta = requests.post(url, json=payload, timeout=10)
        if resposta.status_code == 200:
            print(f"[telegram] ✅ Sinal {'OTC ' if otc else ''}enviado: {direcao} {par} score={score} | entrada às {entrada}")
            return True
        dados = resposta.json()
        print(f"[telegram] ❌ Falha ao enviar: {dados.get('description', resposta.text)}")
        return False
    except Exception as e:
        print(f"[telegram] ❌ Erro: {e}")
        return False


def enviar_mensagem(texto: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": _chat_id_ativo, "text": texto}
    try:
        resposta = requests.post(url, json=payload, timeout=10)
        if resposta.status_code != 200:
            dados = resposta.json()
            print(f"[telegram] ❌ Erro ao enviar mensagem: {dados.get('description', resposta.text)}")
    except Exception as e:
        print(f"[telegram] ❌ Erro: {e}")
