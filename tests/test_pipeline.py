import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pipeline import clean_prices, save_to_sqlite, to_long  # noqa: E402


def sample() -> pd.DataFrame:
    idx = pd.to_datetime(["2024-01-02", "2024-01-01", "2024-01-02", "2024-01-03"])
    return pd.DataFrame({"AAA": [11.0, 10.0, 11.5, None], "BBB": [20.0, 19.0, 20.5, 21.0]}, index=idx)


def test_clean_sorts_dedups_and_fills():
    out = clean_prices(sample())
    assert list(out.index) == sorted(out.index)
    assert len(out) == 3
    assert out["AAA"].isna().sum() == 0


def test_to_long_shape():
    long = to_long(clean_prices(sample()))
    assert set(long.columns) == {"date", "ticker", "close"}
    assert len(long) == 6


def test_save_to_sqlite(tmp_path):
    long = to_long(clean_prices(sample()))
    assert save_to_sqlite(long, tmp_path / "p.db") == 6
