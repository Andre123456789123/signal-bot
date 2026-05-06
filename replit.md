# Binary Options Signal Bot

Automatically generates CALL/PUT signals for forex pairs using EMA/RSI indicators and sends them to Telegram in real time.

## Run & Operate

- **Signal Bot workflow** — runs `cd signal_bot && python main.py` continuously
- `pnpm --filter @workspace/api-server run dev` — run the API server (port 5000)
- Required env secrets: `TWELVE_DATA_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`

## Stack

- Python 3.11
- Libraries: `requests`, `pandas`, `ta`, `python-telegram-bot==13.15`
- Data: Twelve Data API (1-min candles)
- Alerts: Telegram Bot API

## Where things live

- `signal_bot/main.py` — entry point, main loop
- `signal_bot/config.py` — all configuration and env var loading
- `signal_bot/strategy.py` — scoring logic (EMA cross + RSI + candle direction)
- `signal_bot/indicators.py` — EMA and RSI calculations
- `signal_bot/data_provider.py` — Twelve Data API fetcher
- `signal_bot/telegram_bot.py` — Telegram message sender
- `signal_bot/risk_manager.py` — anti-loss pause logic
- `signal_bot/requirements.txt` — Python dependencies

## Architecture decisions

- No database — stats kept in memory, resets on restart
- Score system: 3pts trend + 3pts RSI + 3pts candle = 9 max; signal fires only at score ≥ 6
- Anti-loss system pauses signals after N consecutive losses (configurable in config.py)
- Pairs scanned every 60 seconds in sequence using 1-min M1 candles
- `python-telegram-bot` v13.15 used (sync API, no async complexity)

## Product

- Monitors 5 forex pairs: EUR/USD, GBP/USD, USD/JPY, EUR/JPY, GBP/JPY
- Sends scored CALL/PUT signals to Telegram with entry time
- Tracks win/loss stats and winrate in console
- Pauses automatically after hitting max consecutive losses

## User preferences

- Keep code simple and functional — no databases, no AI, no Selenium
- Portuguese language in spec/comments is fine

## Gotchas

- Twelve Data free tier has rate limits — 60s scan interval is safe
- `TELEGRAM_CHAT_ID` must include `-` for group chats (e.g. `-5299811830`)
- Win/loss tracking requires manual input — bot does not auto-detect trade outcomes
- Risk manager `register_loss()` / `register_win()` must be called manually from main.py if you want automated loss tracking

## Pointers

- Twelve Data API docs: https://twelvedata.com/docs
- Telegram Bot API docs: https://core.telegram.org/bots/api
