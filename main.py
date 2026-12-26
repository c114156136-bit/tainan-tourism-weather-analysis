# 臺南市觀光景點人潮與天氣關聯分析主程式
# ========================================
# D：主程式及整合（main.py）
# 本檔目前僅為小組規格備註，尚未實作。
# ========================================

# 一、負責功能
# 1. 串接 A 的觀光及天氣資料讀取介面。
# 2. 呼叫 B 的 clean_and_merge() 整理並整合資料。
# 3. 將整合資料輸出至 data/final_data.csv，欄位順序依共同規格。
# 4. 呼叫 C 的 analyze_data() 取得統計結果。
# 5. 呼叫 D 的 create_charts() 輸出圖表。
# 6. 確認輸入檔案及必要欄位存在；錯誤需清楚顯示，不可假裝成功。

# 二、預定執行流程
# 1. 從 data/tourism.csv 讀取觀光資料。
# 2. 從 data/weather.csv 讀取天氣資料。
# 3. 清理及依 year、month 左連接資料。
# 4. 輸出 data/final_data.csv。
# 5. 執行統計分析並產生圖表。
# 6. 圖表輸出至 charts/。

# 三、統一匯入介面
# tourism_data.load_tourism_data(path) -> pandas.DataFrame
# weather_data.load_weather_data(path) -> pandas.DataFrame
# clean_data.clean_and_merge(tourism, weather) -> pandas.DataFrame
# analysis.analyze_data(data) -> dict[str, pandas.DataFrame]
# visualization.create_charts(data, results, output_dir) -> list[pathlib.Path]
# 不在本檔重新實作其他組員負責的邏輯。


# ========================================
# 臺南市觀光景點人潮與天氣關聯分析
# D：主程式（main.py）
# ========================================


from pathlib import Path
import sys

import pandas as pd
import tourism_data
import weather_data
import clean_data
import analysis
import visualization

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHART_DIR = BASE_DIR / "charts"
TOURISM_FILE = DATA_DIR / "tourism.csv"
WEATHER_FILE = DATA_DIR / "weather.csv"
FINAL_FILE = DATA_DIR / "final_data.csv"
EXPECTED_COLUMNS = [
    "attraction_name", "year", "month", "visitors",
    "average_temperature_c", "rainfall_mm",
]
EXPECTED_RESULT_COLUMNS = {
    "attraction_totals": ["attraction_name", "total_visitors"],
    "monthly_totals": ["year", "month", "total_visitors"],
    "yearly_totals": ["year", "total_visitors"],
    "weather_correlations": ["weather_factor", "pearson_r"],
}


def validate_final_data(data: pd.DataFrame) -> None:
    if not isinstance(data, pd.DataFrame):
        raise TypeError("B 的 clean_and_merge() 必須回傳 pandas.DataFrame")
    if list(data.columns) != EXPECTED_COLUMNS:
        raise ValueError(
            "整合資料欄位不符合共同規格。\n"
            f"預期：{EXPECTED_COLUMNS}\n實際：{list(data.columns)}"
        )
    if data.empty:
        raise ValueError("整合資料沒有資料列，停止分析。")
    if data[["attraction_name", "year", "month"]].isna().any().any():
        raise ValueError("整合資料的景點或年月不可缺失，請 A/B 確認。")
    if data.duplicated(["attraction_name", "year", "month"]).any():
        raise ValueError("整合資料存在重複的景點年月。")
    # 天氣資料允許缺值；不得把缺值當成 0。
    for col in ["visitors", "average_temperature_c", "rainfall_mm"]:
        values = pd.to_numeric(data[col], errors="coerce")
        invalid = data[col].notna() & values.isna()
        if invalid.any():
            raise ValueError(f"整合資料 {col} 含有非數字內容。")


def validate_analysis_results(results: dict) -> None:
    if not isinstance(results, dict):
        raise TypeError("C 的 analyze_data() 必須回傳 dict")
    for key, columns in EXPECTED_RESULT_COLUMNS.items():
        if key not in results:
            raise ValueError(f"C 的分析結果缺少 {key}")
        table = results[key]
        if not isinstance(table, pd.DataFrame) or list(table.columns) != columns:
            actual = list(table.columns) if isinstance(table, pd.DataFrame) else type(table).__name__
            raise ValueError(f"C 的 {key} 欄位不符合規格，預期 {columns}，實際 {actual}")


def main() -> int:
    print("=" * 58)
    print("臺南市觀光景點人潮與天氣關聯分析")
    print("主程式｜D 組")
    print("=" * 58)
    try:
        for path in [TOURISM_FILE, WEATHER_FILE]:
            if not path.is_file():
                raise FileNotFoundError(f"找不到輸入檔案：{path}")

        print("\n[1/5] 讀取 A 組觀光及天氣資料")
        tourism = tourism_data.load_tourism_data(TOURISM_FILE)
        weather = weather_data.load_weather_data(WEATHER_FILE)
        print(f"觀光資料：{len(tourism)} 筆")
        print(f"天氣資料：{len(weather)} 筆")

        print("\n[2/5] 執行 B 組資料清理與整合")
        final_data = clean_data.clean_and_merge(tourism, weather)
        validate_final_data(final_data)
        print(f"整合完成：{len(final_data)} 筆")

        print("\n[3/5] 儲存整合資料")
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        final_data.to_csv(FINAL_FILE, index=False, encoding="utf-8-sig")
        print(f"已儲存：{FINAL_FILE}")

        print("\n[4/5] 執行 C 組統計分析")
        results = analysis.analyze_data(final_data)
        validate_analysis_results(results)
        for key, table in results.items():
            print(f"{key}：{len(table)} 筆")

        print("\n[5/5] 執行 D 組資料視覺化")
        chart_paths = visualization.create_charts(final_data, results, CHART_DIR)

        print("\n" + "=" * 58)
        print("專題分析流程完成！")
        print(f"整合資料：{FINAL_FILE}")
        print(f"圖表資料夾：{CHART_DIR}")
        print(f"成功產生圖表：{len(chart_paths)} 張")
        print("提醒：相關性不代表因果；降雨缺值不會以 0 取代。")
        print("另請在報告註明赤崁樓自 2025 年起統計口徑改變。")
        print("=" * 58)
        return 0

    except Exception as exc:
        print(f"\n[執行失敗] {type(exc).__name__}: {exc}", file=sys.stderr)
        print("請依錯誤訊息檢查對應組員的模組及 CSV 格式。", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
