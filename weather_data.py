from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"year", "month", "average_temperature_c", "rainfall_mm"}


def load_weather_data(path="data/weather.csv"):
    """Load monthly temperature and rainfall observations from a CSV file."""
    path = Path(path)
    data = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"天氣資料缺少必要欄位：{', '.join(sorted(missing))}")
    return data
