import time
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime
from config import PAIRS, SCAN_INTERVAL_SECONDS
from data_provider import fetch_candles
from strategy import analyze
from telegram_bot import send_signal, send_message
from risk_manager import RiskManager

stats = {"wins": 0, "losses": 0, "signals": 0}
risk = RiskManager()


def print_stats():
    total = stats["wins"] + stats["losses"]
    winrate = (stats["wins"] / total * 100) if total > 0 else 0.0
    print(
        f"\n[stats] Signals: {stats['signals']} | "
        f"Wins: {stats['wins']} | Losses: {stats['losses']} | "
        f"Winrate: {winrate:.1f}%"
    )


def run():
    print("=" * 50)
    print("  Binary Options Signal Bot — Starting up")
    print(f"  Pairs: {', '.join(PAIRS)}")
    print(f"  Scan interval: {SCAN_INTERVAL_SECONDS}s")
    print("=" * 50)
    send_message("🤖 Signal bot started. Monitoring forex pairs on M1.")

    while True:
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Scanning {len(PAIRS)} pairs...")

        if risk.is_paused():
            time.sleep(SCAN_INTERVAL_SECONDS)
            continue

        for pair in PAIRS:
            df = fetch_candles(pair)
            if df is None or len(df) < 30:
                print(f"  [{pair}] Insufficient data, skipping.")
                continue

            result = analyze(df)
            if result:
                stats["signals"] += 1
                direction = result["direction"]
                score = result["score"]
                print(f"  [{pair}] SIGNAL → {direction} | Score: {score}/9 | RSI: {result['rsi']}")
                send_signal(pair, direction, score)
            else:
                print(f"  [{pair}] No signal.")

        print_stats()
        print(f"  Next scan in {SCAN_INTERVAL_SECONDS}s...")
        time.sleep(SCAN_INTERVAL_SECONDS)


if __name__ == "__main__":
    run()
