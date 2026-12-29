# Swing Trader Research Agent (paper-only MVP)

Python scanner for a fixed watchlist. Pulls 1-minute equity bars from Alpaca, evaluates six research engines, stores signals in SQLite, and posts new alerts to Discord with a 30-minute per-signal cooldown.

## Safety and scope

- **No order-placement code exists.** This MVP is a research/alerting system, not an autonomous trader.
- `ALPACA_PAPER` must remain `true`; configuration validation stops startup otherwise.
- Alpaca is used for paper/development infrastructure. Robinhood remains the user's preferred brokerage, but Robinhood says third-party trading APIs require written authorization. Do not use unofficial Robinhood endpoints.
- `SPY` and `QQQ` are ETF proxies for S&P 500 and Nasdaq-100 research. NQ futures are not directly covered in this first build.
- `ANT` and `SPCX` are included as requested, but newly listed securities can have limited history and may not be supported by every data entitlement or broker. Missing data is skipped, not fabricated.
- Gamma-aware and IV/RV engines deliberately return `DATA_REQUIRED` until proper options data is wired in. Underlying candles alone cannot establish dealer gamma or option implied volatility.
- Confidence values are heuristic labels, not calibrated probabilities or evidence of profitability.

## Setup (macOS / Linux)

```bash
cd swing_trader
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e .
cp .env.example .env
```

Create an **Alpaca paper** account and paper API keys. Put them in `.env`. Create a Discord incoming webhook for a private channel and paste its URL into `DISCORD_WEBHOOK_URL`. Treat the webhook URL as a secret.

```bash
# Start scanner
swing-trader
```

The scanner runs immediately and then every five minutes. It stores signals in `data/trading.db`.

## First-pass symbol mapping

- Tech: `NVDA`, `ANT`, `GOOG`, `TSLA`, `SPCX`
- S&P 500 proxy: `SPY`
- Nasdaq-100 proxy: `QQQ`
- NQ futures: not yet implemented; add a futures data adapter and separate session/calendar logic before using futures signals.

## Strategy status

| Engine | MVP status | Notes |
|---|---|---|
| Opening range breakout | Basic | First 30 one-minute bars; only evaluates after 35 bars |
| Volatility expansion | Basic | Bollinger bandwidth expansion + price momentum |
| Gamma-aware | Data required | Needs option OI, Greeks and documented GEX model |
| Trend continuation | Basic | EMA20/EMA50 + RSI filter |
| IV/RV relative value | Data required | Needs option IV/quotes and forecast realized vol |
| Statistical mean reversion | Basic | 20-bar z-score + reversal confirmation |

## Important next steps before trusting signals

1. Add session-aware bar aggregation and a true 30-minute opening range.
2. Add market-wide regime/breadth checks (SPY/QQQ, VIX proxy, sector relative strength).
3. Add option-chain snapshots, quote quality filters, IV surface, Greeks and expiry/strike selection.
4. Add earnings/economic calendar and sourced news; X integration is deferred until API access/cost is selected.
5. Backtest with point-in-time data, realistic bid/ask, fees, slippage, survivorship and look-ahead controls.
6. Add a paper execution simulator only after the signal and option-contract layers are independently validated.

## Cost posture

Start with Alpaca Basic and local SQLite. Basic feeds are constrained (IEX for stocks and indicative options feed); paid OPRA/full-market data may be necessary for meaningful options research. Do not subscribe until the MVP's data needs are confirmed.

## Tests

```bash
pip install -e '.[dev]'
pytest
```
