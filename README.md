# stock-data-pipeline

Small Python pipeline that downloads daily stock prices, cleans them with pandas and stores them in SQLite.

## Steps
1. **Download** adjusted close prices with `yfinance`
2. **Clean**: sort, remove duplicate dates, forward-fill gaps
3. **Reshape** to long format (`date`, `ticker`, `close`)
4. **Store** in a SQLite table

## Usage
```bash
pip install -r requirements.txt
python src/pipeline.py      # writes prices.db
pytest                      # run tests
```

## Stack
Python, pandas, yfinance, SQLite, pytest

> Educational project. Not investment advice.
