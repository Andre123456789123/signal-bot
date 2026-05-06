import requests
from datetime import datetime
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def send_signal(pair: str, direction: str, score: int) -> bool:
    arrow = "🟢" if direction == "CALL" else "🔴"
    arrow_dir = "🔼 CALL" if direction == "CALL" else "🔽 PUT"
    symbol = pair.replace("/", "")
    now = datetime.now().strftime("%H:%M")

    message = (
        f"{arrow} {arrow_dir} — {symbol}\n"
        f"⏰ Entrar às: {now}\n"
        f"📊 M1\n"
        f"💡 Score: {score}/9\n"
        f"🌐 Mercado Aberto"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            print(f"[telegram] Signal sent: {direction} {pair} score={score}")
            return True
        else:
            print(f"[telegram] Failed to send: {response.text}")
            return False
    except Exception as e:
        print(f"[telegram] Error: {e}")
        return False


def send_message(text: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text}
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"[telegram] Error sending message: {e}")
