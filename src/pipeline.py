"""Download, clean and store daily stock prices."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


def download_prices(tickers: list[str], start: str, end: str | None = None) -> pd.DataFrame:
    """Download daily adjusted close prices via yfinance (wide format)."""
    import yfinance as yf

    data = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    prices = data["Close"]
    if isinstance(prices, pd.Series):
        prices = prices.to_frame(tickers[0])
    return prices


def clean_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Sort by date, drop duplicate dates, forward-fill gaps and drop empty rows."""
    out = prices.copy()
    out.index = pd.to_datetime(out.index)
    out = out[~out.index.duplicated(keep="last")].sort_index()
    out = out.ffill().dropna(how="all")
    return out


def to_long(prices: pd.DataFrame) -> pd.DataFrame:
    """Convert wide price table to long format: date, ticker, close."""
    long = prices.reset_index().melt(id_vars=prices.index.name or "index", var_name="ticker", value_name="close")
    long = long.rename(columns={prices.index.name or "index": "date"})
    return long.dropna(subset=["close"])


def save_to_sqlite(long: pd.DataFrame, db_path: str | Path, table: str = "prices") -> int:
    """Write long-format prices to SQLite and return the number of rows."""
    with sqlite3.connect(db_path) as conn:
        long.to_sql(table, conn, if_exists="replace", index=False)
    return len(long)


def run(tickers: list[str], start: str, db_path: str | Path = "prices.db") -> int:
    prices = clean_prices(download_prices(tickers, start))
    return save_to_sqlite(to_long(prices), db_path)


if __name__ == "__main__":
    rows = run(["AAPL", "MSFT", "SAP.DE"], start="2020-01-01")
    print(f"Saved {rows} rows to prices.db")
