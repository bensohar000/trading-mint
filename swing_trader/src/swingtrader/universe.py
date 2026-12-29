"""Approved symbols and liquid index proxies used in the first research build."""

TECH = ("NVDA", "ANT", "GOOG", "TSLA", "SPCX")
# Alpaca equity feed uses ETFs as investable proxies for index research.
INDEX_PROXIES = ("SPY", "QQQ")  # S&P 500 and Nasdaq-100; NQ futures are not enabled here.
WATCHLIST = TECH + INDEX_PROXIES
