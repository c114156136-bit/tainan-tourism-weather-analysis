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
import ast
import importlib
import sys

import tourism_data
import weather_data
import analysis
import visualization


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHART_DIR = BASE_DIR / "charts"
TOURISM_FILE = DATA_DIR / "tourism.csv"
WEATHER_FILE = DATA_DIR / "weather.csv"
FINAL_FILE = DATA_DIR / "final_data.csv"
EXPECTED_FINAL_COLUMNS = [
    "attraction_name",
    "year",
    "month",
    "visitors",
    "average_temperature_c",
    "rainfall_mm",
]


def _load_clean_module():
    """先檢查 B 是否已提供介面，再匯入，避免執行未模組化的舊腳本。"""
    clean_file = BASE_DIR / "clean_data.py"
    if not clean_file.is_file():
        raise RuntimeError(f"找不到 B 的程式檔：{clean_file}")

    try:
        source = clean_file.read_text(encoding="utf-8")
        syntax_tree = ast.parse(source, filename=str(clean_file))
    except (OSError, SyntaxError, UnicodeError) as exc:
        raise RuntimeError(
            "B 的 clean_data.py 無法讀取或有語法錯誤，請 B 檢查。"
            f"\n原始錯誤：{type(exc).__name__}: {exc}"
        ) from exc

    has_interface = any(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == "clean_and_merge"
        for node in syntax_tree.body
    )
    if not has_interface:
        raise RuntimeError(
            "B 的 clean_data.py 尚未提供 clean_and_merge(tourism, weather) 函式。"
            "目前檔案仍是資料檢查腳本，D 暫時無法呼叫。"
            "請 B 完成 README 約定的函式介面後再執行。"
        )

    try:
        module = importlib.import_module("clean_data")
    except Exception as exc:
        raise RuntimeError(
            "B 的 clean_data.py 匯入時發生錯誤，請 B 檢查模組內容。"
            f"\n原始錯誤：{type(exc).__name__}: {exc}"
        ) from exc

    function = getattr(module, "clean_and_merge", None)
    if not callable(function):
        raise RuntimeError("B 的 clean_data.py 未正確提供 clean_and_merge()。")
    return function


def _check_input_files():
    missing = [str(path) for path in (TOURISM_FILE, WEATHER_FILE)
               if not path.is_file()]
    if missing:
        raise FileNotFoundError("找不到必要的輸入 CSV：\n" + "\n".join(missing))


def _check_final_data(data):
    """確認 B 回傳的資料符合 README 六欄格式及順序。"""
    if list(data.columns) != EXPECTED_FINAL_COLUMNS:
        raise ValueError(
            "B 的整合資料欄位不符合共同規格。\n"
            f"預期：{EXPECTED_FINAL_COLUMNS}\n"
            f"實際：{list(data.columns)}"
        )
    if data.empty:
        raise ValueError("整合後資料是空的，停止分析以免產生空白或誤導圖表。")


def main():
    print("=" * 55)
    print("臺南市觀光景點人潮與天氣關聯分析")
    print("主程式｜D 組")
    print("=" * 55)

    try:
        # 1. 確認 A 提供的 CSV 存在。
        print("\n[1/5] 檢查並讀取觀光、天氣資料...")
        _check_input_files()
        tourism = tourism_data.load_tourism_data(TOURISM_FILE)
        weather = weather_data.load_weather_data(WEATHER_FILE)
        print(f"觀光資料：{len(tourism)} 筆")
        print(f"天氣資料：{len(weather)} 筆")

        # 2. 呼叫 B 的正式介面，不在 D 重寫清理及合併邏輯。
        print("[2/5] 呼叫 B 的資料清理與整合功能...")
        clean_and_merge = _load_clean_module()
        final_data = clean_and_merge(tourism, weather)
        _check_final_data(final_data)

        # 3. 儲存 B 回傳的整合資料。
        print("[3/5] 輸出整合資料...")
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        final_data.to_csv(FINAL_FILE, index=False, encoding="utf-8")
        print(f"已輸出：{FINAL_FILE}")

        # 4. 呼叫 C 的統計分析介面。
        print("[4/5] 執行統計分析...")
        results = analysis.analyze_data(final_data)
        expected_keys = {
            "attraction_totals", "monthly_totals",
            "yearly_totals", "weather_correlations"
        }
        if not isinstance(results, dict) or not expected_keys.issubset(results):
            raise ValueError(
                "C 的 analyze_data() 回傳格式不符合共同規格，"
                f"必要鍵為：{sorted(expected_keys)}"
            )

        # 5. 呼叫 D 的圖表功能。
        print("[5/5] 製作資料視覺化圖表...")
        chart_paths = visualization.create_charts(
            final_data, results, CHART_DIR
        )

        print("\n" + "=" * 55)
        print("專題分析流程執行完成！")
        print(f"整合資料：{FINAL_FILE}")
        print(f"圖表資料夾：{CHART_DIR}")
        print(f"成功產生圖表：{len(chart_paths)} 張")
        print("注意：統計相關性不代表天氣造成遊客人數變化。")
        print("=" * 55)
        return 0

    except FileNotFoundError as exc:
        print(f"\n[檔案錯誤] {exc}", file=sys.stderr)
    except Exception as exc:
        print(f"\n[執行失敗] {type(exc).__name__}: {exc}", file=sys.stderr)
        print("請依錯誤訊息確認負責模組及共同資料規格。", file=sys.stderr)

    return 1


if __name__ == "__main__":
    raise SystemExit(main())

