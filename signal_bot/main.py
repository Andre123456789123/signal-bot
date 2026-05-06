import time
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import pytz
from datetime import datetime
from config import PARES, INTERVALO_SCAN_SEGUNDOS, FUSO_HORARIO
from data_provider import buscar_candles
from strategy import analisar
from telegram_bot import enviar_sinal, enviar_mensagem, testar_conexao, detectar_chat_id
from risk_manager import GerenciadorDeRisco
from feedback import iniciar_feedback

estatisticas = {"vitorias": 0, "derrotas": 0, "sinais": 0}
risco = GerenciadorDeRisco()

PAUSA_ENTRE_PARES_SEGUNDOS = 13


def hora_sp() -> str:
    fuso = pytz.timezone(FUSO_HORARIO)
    return datetime.now(fuso).strftime("%H:%M:%S")


def exibir_estatisticas():
    total = estatisticas["vitorias"] + estatisticas["derrotas"]
    taxa = (estatisticas["vitorias"] / total * 100) if total > 0 else 0.0
    print(
        f"\n[estatísticas] Sinais: {estatisticas['sinais']} | "
        f"Vitórias: {estatisticas['vitorias']} | Derrotas: {estatisticas['derrotas']} | "
        f"Taxa de acerto: {taxa:.1f}%"
    )


def executar():
    print("=" * 55)
    print("  🤖 Bot de Sinais — Opções Binárias")
    print(f"  Pares: {', '.join(PARES)}")
    print(f"  Intervalo de análise: {INTERVALO_SCAN_SEGUNDOS}s")
    print(f"  Fuso horário: {FUSO_HORARIO}")
    print(f"  Pausa entre pares: {PAUSA_ENTRE_PARES_SEGUNDOS}s (limite API)")
    print("=" * 55)

    print("\n[telegram] Testando conexão com o bot...")
    detectar_chat_id()

    if not testar_conexao():
        print(
            "[telegram] ⚠️  Não foi possível enviar mensagem ao grupo.\n"
            "[telegram]    Certifique-se de que o bot foi adicionado ao grupo como membro.\n"
            "[telegram]    O bot continuará rodando normalmente.\n"
        )
    else:
        enviar_mensagem(
            "🤖 Bot de sinais iniciado!\n"
            "📊 Monitorando pares forex no M1.\n"
            "🕐 Fuso horário: Horário de Brasília (BRT)\n\n"
            "🎮 Comandos disponíveis:\n"
            "/ganhou — registrar vitória\n"
            "/perdeu — registrar derrota\n"
            "/stats — ver estatísticas"
        )

    iniciar_feedback(estatisticas, risco)

    while True:
        print(f"\n[{hora_sp()} | Brasília] Analisando {len(PARES)} pares...")

        if risco.esta_pausado():
            time.sleep(INTERVALO_SCAN_SEGUNDOS)
            continue

        for i, par in enumerate(PARES):
            df = buscar_candles(par)
            if df is None or len(df) < 30:
                print(f"  [{par}] Dados insuficientes, pulando.")
            else:
                resultado = analisar(df)
                if resultado:
                    estatisticas["sinais"] += 1
                    direcao = resultado["direcao"]
                    score = resultado["score"]
                    print(
                        f"  [{par}] SINAL → {direcao} | "
                        f"Score: {score}/9 | RSI: {resultado['rsi']}"
                    )
                    enviar_sinal(par, direcao, score)
                else:
                    print(f"  [{par}] Sem sinal.")

            if i < len(PARES) - 1:
                time.sleep(PAUSA_ENTRE_PARES_SEGUNDOS)

        exibir_estatisticas()
        tempo_restante = max(5, INTERVALO_SCAN_SEGUNDOS - (PAUSA_ENTRE_PARES_SEGUNDOS * (len(PARES) - 1)))
        print(f"  Aguardando {tempo_restante}s para próxima análise...")
        time.sleep(tempo_restante)


if __name__ == "__main__":
    executar()
