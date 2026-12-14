import pandas as pd


WEATHER_COLUMNS = ["average_temperature_c", "rainfall_mm"]


def summarize(data):
    """Return visitor summaries and weather correlation for the merged dataset."""
    return {
        "各景點總人次": data.groupby("attraction_name")["visitors"].sum().sort_values(ascending=False),
        "各月份平均人次": data.groupby("month")["visitors"].mean().reindex(range(1, 13)),
        "各年度總人次": data.groupby("year")["visitors"].sum(),
        "天氣與人次相關係數": data[["visitors", *WEATHER_COLUMNS]].corr(),
    }
