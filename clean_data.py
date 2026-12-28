"""B：資料清理與整合。提供 clean_and_merge(tourism, weather) 給主程式呼叫。"""
import pandas as pd

TOURISM_COLUMNS = ["attraction_name", "year", "month", "visitors"]
WEATHER_COLUMNS = ["year", "month", "average_temperature_c", "rainfall_mm"]
FINAL_COLUMNS = TOURISM_COLUMNS + WEATHER_COLUMNS[2:]


def _require_columns(df, required, label):
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"{label} 必須是 pandas.DataFrame")
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{label} 缺少必要欄位：{missing}")


def clean_and_merge(tourism: pd.DataFrame, weather: pd.DataFrame) -> pd.DataFrame:
    """檢查 A 的觀光及天氣資料，依 year/month 左連接並回傳六欄整合資料。

    缺失天氣值會保留為 NaN；不將缺失值補成 0，也不修改傳入的 DataFrame。
    發現重複鍵、非法月份、負人次或負降雨量時會明確停止並回報。
    """
    _require_columns(tourism, TOURISM_COLUMNS, "觀光資料")
    _require_columns(weather, WEATHER_COLUMNS, "天氣資料")

    t = tourism[TOURISM_COLUMNS].copy()
    w = weather[WEATHER_COLUMNS].copy()

    t["attraction_name"] = t["attraction_name"].astype("string").str.strip()
    if t["attraction_name"].isna().any() or t["attraction_name"].eq("").any():
        raise ValueError("觀光資料的 attraction_name 不可空白")

    for col in ["year", "month", "visitors"]:
        original = t[col]
        t[col] = pd.to_numeric(original, errors="coerce")
        if (original.notna() & t[col].isna()).any():
            raise ValueError(f"觀光資料 {col} 含非數字內容")
        if t[col].isna().any():
            raise ValueError(f"觀光資料 {col} 不可缺失")
    for col in ["year", "month", "visitors"]:
        if (t[col] % 1 != 0).any():
            raise ValueError(f"觀光資料 {col} 必須是整數")
    t[["year", "month", "visitors"]] = t[["year", "month", "visitors"]].astype("int64")
    if (t["year"] < 1).any() or (~t["month"].between(1, 12)).any():
        raise ValueError("觀光資料年份或月份不合理；月份須介於 1 至 12")
    if (t["visitors"] < 0).any():
        raise ValueError("觀光資料 visitors 不可為負數")
    if t.duplicated(["attraction_name", "year", "month"]).any():
        dup = t.loc[t.duplicated(["attraction_name", "year", "month"], keep=False), TOURISM_COLUMNS]
        raise ValueError("觀光資料景點、年月重複：\n" + dup.to_string(index=False))

    for col in ["year", "month"]:
        original = w[col]
        w[col] = pd.to_numeric(original, errors="coerce")
        if w[col].isna().any() or (original.notna() & w[col].isna()).any():
            raise ValueError(f"天氣資料 {col} 不可缺失且必須為數字")
        if (w[col] % 1 != 0).any():
            raise ValueError(f"天氣資料 {col} 必須是整數")
    w[["year", "month"]] = w[["year", "month"]].astype("int64")
    if (w["year"] < 1).any() or (~w["month"].between(1, 12)).any():
        raise ValueError("天氣資料年份或月份不合理；月份須介於 1 至 12")
    if w.duplicated(["year", "month"]).any():
        dup = w.loc[w.duplicated(["year", "month"], keep=False), WEATHER_COLUMNS]
        raise ValueError("天氣資料年月重複：\n" + dup.to_string(index=False))

    for col in ["average_temperature_c", "rainfall_mm"]:
        original = w[col]
        w[col] = pd.to_numeric(original, errors="coerce")
        invalid = original.notna() & w[col].isna()
        if invalid.any():
            raise ValueError(f"天氣資料 {col} 含非數字內容")
        if w[col].dropna().isin([float("inf"), -float("inf")]).any():
            raise ValueError(f"天氣資料 {col} 不可為無限值")
    if (w["rainfall_mm"].dropna() < 0).any():
        raise ValueError("天氣資料 rainfall_mm 不可為負數")

    merged = t.merge(w, on=["year", "month"], how="left", validate="many_to_one")
    merged = merged[FINAL_COLUMNS].sort_values(
        ["attraction_name", "year", "month"]
    ).reset_index(drop=True)
    if len(merged) != len(t):
        raise RuntimeError("左連接後觀光資料筆數改變，請檢查天氣年月唯一鍵")
    return merged
