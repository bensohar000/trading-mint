import numpy as np
import pandas as pd


def enrich(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return frame
    x = frame.copy()
    close = x["close"].astype(float)
    high = x["high"].astype(float)
    low = x["low"].astype(float)
    volume = x["volume"].astype(float)
    x["ema9"] = close.ewm(span=9, adjust=False).mean()
    x["ema20"] = close.ewm(span=20, adjust=False).mean()
    x["ema50"] = close.ewm(span=50, adjust=False).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    x["rsi14"] = 100 - (100 / (1 + rs))
    prev_close = close.shift(1)
    tr = pd.concat([(high - low), (high - prev_close).abs(), (low - prev_close).abs()], axis=1).max(axis=1)
    x["atr14"] = tr.rolling(14).mean()
    typical = (high + low + close) / 3
    # Reset VWAP at each regular trading date instead of carrying it across sessions.
    session_key = pd.Index(x.index.date)
    cum_pv = (typical * volume).groupby(session_key).cumsum()
    cum_vol = volume.groupby(session_key).cumsum().replace(0, np.nan)
    x["vwap"] = cum_pv / cum_vol
    x["vol_sma20"] = volume.rolling(20).mean()
    x["bb_mid"] = close.rolling(20).mean()
    x["bb_std"] = close.rolling(20).std()
    x["bb_width"] = (4 * x["bb_std"]) / x["bb_mid"]
    x["ret"] = close.pct_change()
    x["rv20"] = x["ret"].rolling(20).std() * np.sqrt(78 * 252)
    return x
