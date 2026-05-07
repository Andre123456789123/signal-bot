# Binary Options Signal Bot

Automatically generates CALL/PUT signals for forex + OTC pairs using EMA/RSI indicators, sends them to Telegram in real time, and exposes a React dashboard with live stats and configurable settings.

## Run & Operate

- **Signal Bot workflow** — runs `cd signal_bot && python main.py` continuously
- `pnpm --filter @workspace/api-server run dev` — API server (port 5000)
- `pnpm --filter @workspace/dashboard run dev` — React dashboard
- Required env secrets: `TWELVE_DATA_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`

## Stack

- Python 3.11 — `requests`, `pandas`, `ta`, `python-telegram-bot==13.15`, `pytz`
- Node.js / Express — API server
- React + Vite — dashboard
- Data: Twelve Data API (1-min candles)
- Alerts: Telegram Bot API

## Where things live

- `signal_bot/main.py` — entry point, main loop
- `signal_bot/config.py` — pairs config (PARES, PARES_OTC, OTC_MAPA_DADOS)
- `signal_bot/strategy.py` — scoring logic (EMA cross + RSI + candle direction); reads score_minimo from settings.json at runtime
- `signal_bot/market_hours.py` — reads settings.json for mode + auto weekend→OTC detection
- `signal_bot/shared/stats.json` — written by bot, read by API (sinais, histórico, modo)
- `signal_bot/shared/settings.json` — written by dashboard API, read by bot (score_minimo, modo)
- `artifacts/api-server/src/routes/bot.ts` — GET/POST /api/bot/stats, /historico, /settings
- `artifacts/dashboard/src/pages/dashboard.tsx` — main dashboard UI
- `artifacts/dashboard/src/hooks/use-bot-data.ts` — data + settings fetching hooks

## Architecture decisions

- No database — stats kept in memory, reset on restart; shared via JSON files on filesystem
- Score system: 3pts trend + 3pts RSI + 3pts candle = 9 max; threshold configurable via dashboard
- Settings (score_minimo, modo) persisted in `shared/settings.json`, read by bot on every pair scan
- OTC pairs use same Twelve Data API mapped to underlying forex symbol (OTC_MAPA_DADOS)
- Weekends auto-switch to OTC-only mode; dashboard can override to OTC/REGULAR/AMBOS
- Stats saved immediately after each signal (not just end of cycle) for real-time dashboard

## Product

- Monitors 5 regular pairs + 7 OTC pairs (EUR/USD, GBP/USD, USD/JPY, EUR/JPY, GBP/JPY, AUD/USD, USD/CAD)
- Dashboard settings panel: score mínimo (1–9) and market mode (Regular / OTC / Ambos)
- Sends scored CALL/PUT signals to Telegram with 📌 OTC or 🌐 Mercado Aberto labels
- Dashboard shows REG/OTC badge per signal, live mode indicator, score bars
- Feedback via Telegram: /ganhou, /perdeu, /stats

## User preferences

- Keep code simple and functional — no databases, no AI, no Selenium
- Portuguese language in spec/comments is fine

## Gotchas

- Twelve Data free tier: 8 req/min → 11s pause between pairs; 12 pairs ≈ 2min per full cycle
- `TELEGRAM_CHAT_ID` must include `-` for group chats (e.g. `-5299811830`)
- Win/loss tracking requires manual Telegram commands — bot does not auto-detect outcomes
- `OTC_FORCAR = True` in config.py forces OTC mode regardless of settings.json

## Pointers

- Twelve Data API docs: https://twelvedata.com/docs
- Telegram Bot API docs: https://core.telegram.org/bots/api
