from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"attraction_name", "year", "month", "visitors"}


def load_tourism_data(path="data/tourism.csv"):
    """Load monthly attraction visitor counts from a CSV file."""
    path = Path(path)
    data = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"觀光資料缺少必要欄位：{', '.join(sorted(missing))}")
    return data
