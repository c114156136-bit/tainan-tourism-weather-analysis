from pathlib import Path

from analysis import summarize
from clean_data import clean_and_merge
from tourism_data import load_tourism_data
from visualization import create_charts
from weather_data import load_weather_data


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"


def main():
    tourism = load_tourism_data(DATA_DIR / "tourism.csv")
    weather = load_weather_data(DATA_DIR / "weather.csv")
    if tourism.empty or weather.empty:
        raise ValueError("請先在 data/tourism.csv 與 data/weather.csv 填入資料列。")

    merged = clean_and_merge(tourism, weather)
    merged.to_csv(DATA_DIR / "final_data.csv", index=False, encoding="utf-8-sig")

    for title, table in summarize(merged).items():
        print(f"\n{title}\n{table}")

    create_charts(merged, ROOT / "charts")
    print("\n分析完成：整合資料已儲存至 data/final_data.csv，圖表位於 charts/。")


if __name__ == "__main__":
    main()
