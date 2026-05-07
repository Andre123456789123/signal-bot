import time
import sys
import os
import json
sys.path.insert(0, os.path.dirname(__file__))

import pytz
from datetime import datetime
from config import PARES, PARES_OTC, INTERVALO_SCAN_SEGUNDOS, FUSO_HORARIO
from data_provider import buscar_candles
from strategy import analisar
from telegram_bot import enviar_sinal, enviar_mensagem, testar_conexao, detectar_chat_id, hora_entrada_sao_paulo
from risk_manager import GerenciadorDeRisco
from feedback import iniciar_feedback
from market_hours import pares_ativos, modo_atual, e_fim_de_semana
from keepalive import iniciar as iniciar_keepalive

estatisticas = {"vitorias": 0, "derrotas": 0, "sinais": 0}
risco = GerenciadorDeRisco()

PAUSA_ENTRE_PARES_SEGUNDOS = 11
ARQUIVO_STATS = os.path.join(os.path.dirname(__file__), "shared", "stats.json")
_historico: list = []
MAX_HISTORICO = 50


def hora_sp() -> str:
    fuso = pytz.timezone(FUSO_HORARIO)
    return datetime.now(fuso).strftime("%H:%M:%S")


def timestamp_sp() -> str:
    fuso = pytz.timezone(FUSO_HORARIO)
    return datetime.now(fuso).isoformat()


def salvar_stats() -> None:
    total = estatisticas["vitorias"] + estatisticas["derrotas"]
    taxa = round((estatisticas["vitorias"] / total * 100), 1) if total > 0 else 0.0
    dados = {
        "sinais": estatisticas["sinais"],
        "vitorias": estatisticas["vitorias"],
        "derrotas": estatisticas["derrotas"],
        "taxa": taxa,
        "pausado": risco.esta_pausado_silencioso(),
        "ultimo_scan": timestamp_sp(),
        "modo": modo_atual(),
        "historico": _historico[-MAX_HISTORICO:],
    }
    os.makedirs(os.path.dirname(ARQUIVO_STATS), exist_ok=True)
    with open(ARQUIVO_STATS, "w") as f:
        json.dump(dados, f, ensure_ascii=False)


def exibir_estatisticas():
    total = estatisticas["vitorias"] + estatisticas["derrotas"]
    taxa = (estatisticas["vitorias"] / total * 100) if total > 0 else 0.0
    print(
        f"\n[estatísticas] Sinais: {estatisticas['sinais']} | "
        f"Vitórias: {estatisticas['vitorias']} | Derrotas: {estatisticas['derrotas']} | "
        f"Taxa de acerto: {taxa:.1f}%"
    )


def analisar_par(par: str, otc: bool) -> None:
    from config import OTC_MAPA_DADOS
    par_dados = OTC_MAPA_DADOS.get(par, par) if otc else par
    df = buscar_candles(par_dados)
    if df is None or len(df) < 30:
        print(f"  [{par}] Dados insuficientes, pulando.")
        return

    resultado = analisar(df)
    tipo = "OTC" if otc else "REG"
    if resultado:
        estatisticas["sinais"] += 1
        direcao = resultado["direcao"]
        score = resultado["score"]
        entrada = hora_entrada_sao_paulo()
        print(
            f"  [{par}] [{tipo}] SINAL → {direcao} | "
            f"Score: {score}/9 | RSI: {resultado['rsi']} | Entrada: {entrada}"
        )
        enviar_sinal(par, direcao, score, otc=otc)
        _historico.append({
            "par": par,
            "direcao": direcao,
            "score": score,
            "rsi": resultado["rsi"],
            "entrada": entrada,
            "horario": timestamp_sp(),
            "resultado": None,
            "otc": otc,
        })
        salvar_stats()
    else:
        print(f"  [{par}] [{tipo}] Sem sinal.")


def executar():
    print("=" * 55)
    print("  🤖 Bot de Sinais — Opções Binárias")
    print(f"  Pares regulares: {', '.join(PARES)}")
    print(f"  Pares OTC: {', '.join(PARES_OTC)}")
    print(f"  Intervalo de análise: {INTERVALO_SCAN_SEGUNDOS}s")
    print(f"  Fuso horário: {FUSO_HORARIO}")
    print("=" * 55)

    salvar_stats()

    print("\n[telegram] Testando conexão com o bot...")
    detectar_chat_id()

    fim_de_semana = e_fim_de_semana()
    modo_desc = "🔴 Fim de semana — apenas OTC" if fim_de_semana else "📅 Dias úteis — Regular + OTC"

    if not testar_conexao():
        print(
            "[telegram] ⚠️  Não foi possível enviar mensagem ao grupo.\n"
            "[telegram]    Certifique-se de que o bot foi adicionado ao grupo como membro.\n"
            "[telegram]    O bot continuará rodando normalmente.\n"
        )
    else:
        enviar_mensagem(
            f"🤖 Bot de sinais iniciado!\n"
            f"📊 M1 | Regular + OTC\n"
            f"🕐 Horário de Brasília | Entrada +1 min\n"
            f"{modo_desc}\n\n"
            f"🎮 Comandos:\n"
            f"/ganhou — registrar vitória\n"
            f"/perdeu — registrar derrota\n"
            f"/stats — ver estatísticas"
        )

    iniciar_feedback(estatisticas, risco, salvar_stats)
    iniciar_keepalive()

    while True:
        regulares, otc_list = pares_ativos(PARES, PARES_OTC)
        modo = modo_atual()
        total_pares = len(regulares) + len(otc_list)

        print(f"\n[{hora_sp()} | Brasília] Modo: {modo} | Analisando {total_pares} pares...")

        if risco.esta_pausado():
            salvar_stats()
            time.sleep(INTERVALO_SCAN_SEGUNDOS)
            continue

        todos_pares = [(p, False) for p in regulares] + [(p, True) for p in otc_list]

        for i, (par, otc) in enumerate(todos_pares):
            analisar_par(par, otc)
            if i < len(todos_pares) - 1:
                time.sleep(PAUSA_ENTRE_PARES_SEGUNDOS)

        exibir_estatisticas()
        salvar_stats()

        tempo_scan = PAUSA_ENTRE_PARES_SEGUNDOS * max(0, total_pares - 1)
        tempo_restante = max(5, INTERVALO_SCAN_SEGUNDOS - tempo_scan)
        print(f"  Aguardando {tempo_restante}s para próxima análise...")
        time.sleep(tempo_restante)


if __name__ == "__main__":
    executar()
