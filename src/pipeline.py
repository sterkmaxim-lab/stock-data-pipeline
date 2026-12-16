"""Download, clean and store daily stock prices."""
from __future__ import annotations

import argparse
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


def load_prices(db_path: str | Path, table: str = "prices") -> pd.DataFrame:
    """Read stored prices back as a wide table (index = date, columns = tickers)."""
    with sqlite3.connect(db_path) as conn:
        long = pd.read_sql_query(f'SELECT date, ticker, close FROM "{table}"', conn, parse_dates=["date"])
    return long.pivot(index="date", columns="ticker", values="close").sort_index()


def run(tickers: list[str], start: str, db_path: str | Path = "prices.db") -> int:
    prices = clean_prices(download_prices(tickers, start))
    return save_to_sqlite(to_long(prices), db_path)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download and store daily stock prices.")
    parser.add_argument("tickers", nargs="*", default=["AAPL", "MSFT", "SAP.DE"], help="ticker symbols")
    parser.add_argument("--start", default="2020-01-01", help="start date (YYYY-MM-DD)")
    parser.add_argument("--db", default="prices.db", help="SQLite file to write")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    rows = run(args.tickers, start=args.start, db_path=args.db)
    print(f"Saved {rows} rows for {', '.join(args.tickers)} to {args.db}")


if __name__ == "__main__":
    main()
