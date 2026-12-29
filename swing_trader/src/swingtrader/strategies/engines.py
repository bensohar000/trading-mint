"""Research signals only. No order placement occurs in this package."""
from datetime import datetime, timezone

import pandas as pd

from swingtrader.models import Signal


STRATEGIES = (
    "opening_range_breakout",
    "volatility_expansion",
    "gamma_aware_regime",
    "trend_continuation",
    "iv_rv_relative_value",
    "statistical_mean_reversion",
)


def _signal(symbol: str, name: str, direction: str, status: str, price: float,
            confidence: float, rationale: list[str], trigger: str, invalidation: str,
            target: str, quality: str = "underlying-only; options contract not selected") -> Signal:
    return Signal(symbol, name, direction, status, datetime.now(timezone.utc).isoformat(),
                  round(price, 4), confidence, rationale, trigger, invalidation, target, quality)


def evaluate_all(symbol: str, bars: pd.DataFrame) -> list[Signal]:
    if bars.empty or len(bars) < 60:
        return [_signal(symbol, "data_quality", "NONE", "INSUFFICIENT_DATA", 0, 0,
                        ["At least 60 intraday bars are required; new listings may not have enough history."],
                        "N/A", "N/A", "N/A")]
    x = bars
    last = x.iloc[-1]
    prev = x.iloc[-2]
    price = float(last.close)
    atr = float(last.atr14) if pd.notna(last.atr14) else price * 0.01
    vol_ratio = float(last.volume / last.vol_sma20) if pd.notna(last.vol_sma20) and last.vol_sma20 else 0
    rsi = float(last.rsi14) if pd.notna(last.rsi14) else 50
    out: list[Signal] = []

    # ORB approximation: first 30 minutes of the current session, only after that window.
    session = x[x.index.date == x.index[-1].date()]
    if len(session) >= 35:
        opening = session.iloc[:30]
        or_high, or_low = float(opening.high.max()), float(opening.low.min())
        if price > or_high and vol_ratio >= 1.3 and price > float(last.vwap):
            out.append(_signal(symbol, "opening_range_breakout", "CALL", "WATCH", price, .68,
                               ["Price above first-30-minute range", "Volume above 1.3x recent average", "Above VWAP"],
                               f"Hold above {or_high:.2f}", f"Below {or_low:.2f}", f"Measure 2R from entry"))
        elif price < or_low and vol_ratio >= 1.3 and price < float(last.vwap):
            out.append(_signal(symbol, "opening_range_breakout", "PUT", "WATCH", price, .68,
                               ["Price below first-30-minute range", "Volume above 1.3x recent average", "Below VWAP"],
                               f"Hold below {or_low:.2f}", f"Above {or_high:.2f}", "Measure 2R from entry"))

    # Volatility expansion: bandwidth and realized vol rising from recent compression.
    if len(x) >= 50 and pd.notna(last.bb_width) and pd.notna(x.bb_width.iloc[-10]):
        compressed = float(x.bb_width.iloc[-10:-2].mean())
        expanding = float(last.bb_width) > compressed * 1.15
        momentum = price > float(last.ema20) and price > float(prev.close)
        if expanding and momentum:
            out.append(_signal(symbol, "volatility_expansion", "CALL", "WATCH", price, .60,
                               ["Bollinger bandwidth expanding from recent compression", "Positive short-term momentum"],
                               "Confirm close above recent swing high", f"Below EMA20 ({last.ema20:.2f})", "Target at least 2R"))
        elif expanding and price < float(last.ema20) and price < float(prev.close):
            out.append(_signal(symbol, "volatility_expansion", "PUT", "WATCH", price, .60,
                               ["Bollinger bandwidth expanding from recent compression", "Negative short-term momentum"],
                               "Confirm close below recent swing low", f"Above EMA20 ({last.ema20:.2f})", "Target at least 2R"))

    # Gamma-aware is intentionally a regime placeholder until defensible dealer-positioning data is connected.
    out.append(_signal(symbol, "gamma_aware_regime", "NONE", "DATA_REQUIRED", price, 0,
                       ["Requires options chain, open interest, Greeks and an explicitly documented GEX model.",
                        "Public GEX estimates are noisy; no gamma direction is inferred from stock candles."],
                       "No trade until validated gamma estimate exists", "N/A", "N/A",
                       "underlying bars are insufficient; no dealer gamma data connected"))

    # Trend continuation.
    if price > float(last.ema20) > float(last.ema50) and 45 <= rsi <= 68:
        out.append(_signal(symbol, "trend_continuation", "CALL", "WATCH", price, .64,
                           ["EMA20 above EMA50", "Price above EMA20", f"RSI {rsi:.1f} is not extremely overbought"],
                           f"Pullback holds EMA20 near {last.ema20:.2f}", f"Below EMA50 ({last.ema50:.2f})", "Target at least 2R"))
    elif price < float(last.ema20) < float(last.ema50) and 32 <= rsi <= 55:
        out.append(_signal(symbol, "trend_continuation", "PUT", "WATCH", price, .64,
                           ["EMA20 below EMA50", "Price below EMA20", f"RSI {rsi:.1f}"],
                           f"Rally rejects EMA20 near {last.ema20:.2f}", f"Above EMA50 ({last.ema50:.2f})", "Target at least 2R"))

    # IV/RV cannot be assessed from underlying bars alone; never substitute realized vol for IV.
    out.append(_signal(symbol, "iv_rv_relative_value", "NONE", "DATA_REQUIRED", price, 0,
                       ["Requires timestamped option IV/quotes and a realized-volatility forecast.",
                        "No cheap/expensive option conclusion is made without option-market data."],
                       "No trade until IV data is available", "N/A", "N/A",
                       "underlying bars are insufficient; options IV data not connected"))

    # Mean reversion: z-score against 20-bar mean plus reversal confirmation.
    mean = float(x.close.rolling(20).mean().iloc[-1])
    std = float(x.close.rolling(20).std().iloc[-1])
    z = (price - mean) / std if std else 0
    if z <= -2 and price > float(prev.close) and rsi < 40:
        out.append(_signal(symbol, "statistical_mean_reversion", "CALL", "WATCH", price, .58,
                           [f"20-bar z-score {z:.2f}", "Positive reversal candle", f"RSI {rsi:.1f}"],
                           "Reversal high breaks", f"Below recent low; ATR {atr:.2f}", "Reversion toward 20-bar mean"))
    elif z >= 2 and price < float(prev.close) and rsi > 60:
        out.append(_signal(symbol, "statistical_mean_reversion", "PUT", "WATCH", price, .58,
                           [f"20-bar z-score {z:.2f}", "Negative reversal candle", f"RSI {rsi:.1f}"],
                           "Reversal low breaks", f"Above recent high; ATR {atr:.2f}", "Reversion toward 20-bar mean"))
    return out
