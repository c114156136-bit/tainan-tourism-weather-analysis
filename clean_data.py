# 臺南市觀光景點人潮與天氣關聯分析－資料清理與整合
# ========================================
# B：資料清理與整合（clean_data.py）
# 本檔目前僅為小組規格備註，尚未實作。
# ========================================

# 一、負責功能
# 1. 讀取 A 提供的觀光與天氣 DataFrame，檢查必要欄位及資料型態。
# 2. 統一年份、月份及數值格式，月份限 1–12。
# 3. 檢查空值、重複鍵、負數及不合理資料，記錄問題並回報 A。
# 4. 依 year、month 將天氣資料左連接至觀光資料，保留沒有天氣配對的觀光列。
# 5. 將結果輸出至 data/final_data.csv；不可在清理時靜默刪除或猜測修補資料。

# 二、預定函式介面
# clean_and_merge(tourism, weather) -> pandas.DataFrame
# tourism 欄位：attraction_name, year, month, visitors。
# weather 欄位：year, month, average_temperature_c, rainfall_mm。
# 回傳欄位及順序：
# attraction_name, year, month, visitors, average_temperature_c, rainfall_mm。

# 三、統一清理規則
# 1. year 使用西元年整數；month 使用 1–12 整數。
# 2. visitors 為非負整數；溫度為攝氏度數值；rainfall_mm 為非負數值。
# 3. 觀光資料唯一鍵為 attraction_name + year + month。
# 4. 天氣資料唯一鍵為 year + month。
# 5. 缺失值保留為空值；空白與 0 意義不同，不得互相替代。
# 6. 遇到重複鍵或資料異常時明確回報，不可任意去重或覆寫原始 CSV。
# 7. CSV 使用 UTF-8，不輸出 Pandas 索引欄。

from __future__ import annotations


import pandas as pd


TOURISM_COLUMNS = ["attraction_name", "year", "month", "visitors"]
WEATHER_COLUMNS = ["year", "month", "average_temperature_c", "rainfall_mm"]
FINAL_COLUMNS = [
    "attraction_name", "year", "month", "visitors",
    "average_temperature_c", "rainfall_mm",
]




def _require_columns(df: pd.DataFrame, expected: list[str], label: str) -> None:
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"{label} 必須是 pandas.DataFrame")
    missing = [c for c in expected if c not in df.columns]
    if missing:
        raise ValueError(f"{label} 缺少必要欄位：{missing}")




def _numeric(df: pd.DataFrame, columns: list[str], label: str) -> pd.DataFrame:
    result = df.copy()
    for col in columns:
        original = result[col]
        converted = pd.to_numeric(original, errors="coerce")
        invalid = original.notna() & converted.isna()
        if invalid.any():
            row = result.index[invalid][0]
            raise ValueError(f"{label} 的 {col} 欄位第 {row + 2} 列不是有效數字")
        if converted.dropna().isin([float("inf"), float("-inf")]).any():
            raise ValueError(f"{label} 的 {col} 欄位不可包含無限值")
        result[col] = converted
    return result




def clean_and_merge(tourism: pd.DataFrame, weather: pd.DataFrame) -> pd.DataFrame:
    """驗證觀光及天氣資料，依 year/month 左連接並回傳共同六欄。"""
    _require_columns(tourism, TOURISM_COLUMNS, "觀光資料")
    _require_columns(weather, WEATHER_COLUMNS, "天氣資料")


    t = tourism[TOURISM_COLUMNS].copy()
    w = weather[WEATHER_COLUMNS].copy()


    if t["attraction_name"].isna().any() or t["attraction_name"].astype(str).str.strip().eq("").any():
        raise ValueError("觀光資料 attraction_name 不可缺失或空白")
    t["attraction_name"] = t["attraction_name"].astype("string").str.strip()


    t = _numeric(t, ["year", "month", "visitors"], "觀光資料")
    w = _numeric(w, ["year", "month", "average_temperature_c", "rainfall_mm"], "天氣資料")


    for label, frame in [("觀光資料", t), ("天氣資料", w)]:
        if frame[["year", "month"]].isna().any().any():
            raise ValueError(f"{label} year、month 不可缺失")
        if not frame["year"].between(2023, 2025).all():
            raise ValueError(f"{label} 年份必須在 2023–2025 範圍")
        if not frame["month"].between(1, 12).all():
            raise ValueError(f"{label} month 必須介於 1–12")
        if (frame[["year", "month"]].dropna() % 1 != 0).any().any():
            raise ValueError(f"{label} year、month 必須為整數")
        frame["year"] = frame["year"].astype(int)
        frame["month"] = frame["month"].astype(int)


    if t["visitors"].dropna().lt(0).any():
        raise ValueError("觀光資料 visitors 不可為負數")
    if (t["visitors"].dropna() % 1 != 0).any():
        raise ValueError("觀光資料 visitors 必須為整數")
    if w["rainfall_mm"].dropna().lt(0).any():
        raise ValueError("天氣資料 rainfall_mm 不可為負數")


    if t.duplicated(["attraction_name", "year", "month"]).any():
        dup = t.loc[t.duplicated(["attraction_name", "year", "month"], keep=False),
                    ["attraction_name", "year", "month"]].head(1).to_dict("records")[0]
        raise ValueError(f"觀光資料景點年月重複：{dup}")
    if w.duplicated(["year", "month"]).any():
        dup = w.loc[w.duplicated(["year", "month"], keep=False), ["year", "month"]].head(1).to_dict("records")[0]
        raise ValueError(f"天氣資料年月重複：{dup}")


    merged = t.merge(w, on=["year", "month"], how="left", validate="many_to_one", sort=False)
    merged = merged[FINAL_COLUMNS].sort_values(
        ["attraction_name", "year", "month"]
    ).reset_index(drop=True)
    return merged


