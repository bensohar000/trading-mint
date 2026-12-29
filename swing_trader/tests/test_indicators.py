import pandas as pd
from swingtrader.indicators import enrich


def test_indicators_add_expected_columns():
    idx = pd.date_range("2026-01-01", periods=100, freq="min", tz="UTC")
    frame = pd.DataFrame({
        "open": range(100, 200), "high": range(101, 201),
        "low": range(99, 199), "close": range(100, 200),
        "volume": [1000] * 100,
    }, index=idx)
    result = enrich(frame)
    assert {"ema20", "ema50", "rsi14", "atr14", "vwap", "bb_width"}.issubset(result.columns)
