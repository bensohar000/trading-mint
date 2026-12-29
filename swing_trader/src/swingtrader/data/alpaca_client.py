from datetime import datetime, timedelta, timezone

import pandas as pd
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame

from swingtrader.config import Settings


class AlpacaMarketData:
    def __init__(self, settings: Settings):
        self.client = StockHistoricalDataClient(settings.alpaca_api_key, settings.alpaca_secret_key)
        self.feed = settings.data_feed

    def bars(self, symbol: str, days: int = 5) -> pd.DataFrame:
        end = datetime.now(timezone.utc)
        start = end - timedelta(days=days)
        request = StockBarsRequest(
            symbol_or_symbols=symbol,
            timeframe=TimeFrame.Minute,
            start=start,
            end=end,
            limit=10000,
            feed=self.feed,
        )
        frame = self.client.get_stock_bars(request).df
        if frame.empty:
            return frame
        if isinstance(frame.index, pd.MultiIndex):
            try:
                frame = frame.xs(symbol, level="symbol")
            except KeyError:
                return pd.DataFrame()
        return frame.sort_index()
