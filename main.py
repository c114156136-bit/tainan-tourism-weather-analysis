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

import tourism_data
import weather_data
import clean_data
import analysis
import visualization


# 專題資料夾位置
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
CHART_DIR = BASE_DIR / "charts"


def main():

    print("================================")
    print("臺南市觀光景點人潮與天氣關聯分析")
    print("================================")

    try:

        # 1. 讀取觀光資料
        print("\n[1/5] 讀取觀光資料...")
        tourism = tourism_data.load_tourism_data(
            DATA_DIR / "tourism.csv"
        )

        # 2. 讀取天氣資料
        print("[2/5] 讀取天氣資料...")
        weather = weather_data.load_weather_data(
            DATA_DIR / "weather.csv"
        )

        # 3. 清理及整合資料
        print("[3/5] 整理及整合資料...")
        final_data = clean_data.clean_and_merge(
            tourism, weather
        )

        DATA_DIR.mkdir(exist_ok=True)

        final_data.to_csv(
            DATA_DIR / "final_data.csv",
            index=False,
            encoding="utf-8-sig"
        )

        # 4. 統計分析
        print("[4/5] 執行統計分析...")
        results = analysis.analyze_data(final_data)

        # 5. 製作圖表
        print("[5/5] 製作資料視覺化...")
        chart_paths = visualization.create_charts(
            final_data,
            results,
            CHART_DIR
        )

        print("\n================================")
        print("專題分析執行完成！")
        print(f"整合資料：{DATA_DIR / 'final_data.csv'}")
        print(f"產生圖表：{len(chart_paths)} 張")
        print("================================")

    except FileNotFoundError as e:
        print(f"找不到檔案：{e}")

    except Exception as e:
        print(f"執行發生錯誤：{e}")


if __name__ == "__main__":
    main()
