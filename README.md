# stock-data-pipeline

![stock-data-pipeline](docs/banner.png)

[![CI](https://github.com/sterkmaxim-lab/stock-data-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/sterkmaxim-lab/stock-data-pipeline/actions/workflows/ci.yml)

Small Python pipeline that downloads daily stock prices, cleans them with pandas and stores them in SQLite.

## Steps
1. **Download** adjusted close prices with `yfinance`
2. **Clean**: sort, remove duplicate dates, forward-fill gaps
3. **Reshape** to long format (`date`, `ticker`, `close`)
4. **Store** in a SQLite table, and **load** it back as a wide table with `load_prices`

## Usage
```bash
pip install -r requirements.txt

# defaults: AAPL MSFT SAP.DE since 2020-01-01 -> prices.db
python src/pipeline.py

# custom tickers, start date and output file
python src/pipeline.py TSLA NVDA --start 2022-01-01 --db my_prices.db
```

Read the data back in Python:
```python
from pipeline import load_prices
prices = load_prices("prices.db")   # index = date, one column per ticker
```

## Development
```bash
pytest
```
Tests run automatically on every push via GitHub Actions (Python 3.10 and 3.12).

## Stack
Python, pandas, yfinance, SQLite, pytest

> Educational project. Not investment advice.
