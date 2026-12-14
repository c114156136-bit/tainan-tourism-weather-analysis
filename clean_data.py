import pandas as pd


TOURISM_COLUMNS = {"attraction_name", "year", "month", "visitors"}
WEATHER_COLUMNS = {"year", "month", "average_temperature_c", "rainfall_mm"}


def _validate_period(data, label):
    data = data.copy()
    for column in ("year", "month"):
        data[column] = pd.to_numeric(data[column], errors="raise").astype("int64")
    if (data["year"] <= 0).any():
        raise ValueError(f"{label}資料的 year 必須為正整數。")
    if not data["month"].between(1, 12).all():
        raise ValueError(f"{label}資料的 month 必須介於 1 到 12。")
    return data


def clean_and_merge(tourism, weather):
    """Validate monthly inputs and join weather data onto each attraction record."""
    missing_tourism = TOURISM_COLUMNS - set(tourism.columns)
    missing_weather = WEATHER_COLUMNS - set(weather.columns)
    if missing_tourism or missing_weather:
        raise ValueError(
            f"必要欄位缺漏：觀光={sorted(missing_tourism)}，天氣={sorted(missing_weather)}"
        )

    tourism = _validate_period(tourism.drop_duplicates(), "觀光")
    weather = _validate_period(weather.drop_duplicates(), "天氣")
    if tourism[["attraction_name", "year", "month", "visitors"]].isna().any().any():
        raise ValueError("觀光資料的景點、年月及遊客人數不可空白。")
    if weather[["year", "month", "average_temperature_c", "rainfall_mm"]].isna().any().any():
        raise ValueError("天氣資料的年月、平均氣溫及降雨量不可空白。")

    for column in ("visitors",):
        tourism[column] = pd.to_numeric(tourism[column], errors="raise")
    for column in ("average_temperature_c", "rainfall_mm"):
        weather[column] = pd.to_numeric(weather[column], errors="raise")
    if (tourism["visitors"] < 0).any() or (weather["rainfall_mm"] < 0).any():
        raise ValueError("遊客人數及降雨量不可為負數。")

    tourism_key = ["attraction_name", "year", "month"]
    weather_key = ["year", "month"]
    if tourism.duplicated(tourism_key).any():
        raise ValueError("觀光資料存在重複的景點年月紀錄。")
    if weather.duplicated(weather_key).any():
        raise ValueError("天氣資料存在重複的年月紀錄。")

    return tourism.merge(weather, on=weather_key, how="left", validate="many_to_one")
