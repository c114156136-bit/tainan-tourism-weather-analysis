"""組員 A｜讀取標準 CSV，另提供 collect_weather() 從官網重新蒐集。
中央氣象署臺南站月資料，下載日 2026-12-14。2023–2025 年使用同站，非各景點實測。
https://www.cwa.gov.tw/V8/C/C/Statistics/monthlydata.html
取月平均氣溫（°C）和月累積降水量（mm），沿用原單位。
2023-02、03、11，2024-01，2025-10 降水為 T（微量），無確切數值，
數值欄留空以免誤作實測零，分析降雨相關時排除，氣溫分析仍可使用。
"""
import re
from urllib.request import urlopen

import pandas as pd

COLUMNS = ['year', 'month', 'average_temperature_c', 'rainfall_mm']


def load_weather_data(path) -> pd.DataFrame:
    """驗證欄位、數值及唯一鍵。保留空值，異常時回報原檔位置。"""
    try:
        df = pd.read_csv(path, encoding="utf-8", dtype="string", keep_default_na=False,
                         na_values=[""], skip_blank_lines=False)
    except (OSError, ValueError) as exc:
        raise ValueError(f"無法讀取 {path}，請檢查路徑、權限及 UTF-8 CSV 格式。{exc}") from exc
    if list(df.columns) != COLUMNS or not isinstance(df.index, pd.RangeIndex):
        raise ValueError(f"{path} 每列須有四欄，依序為 {COLUMNS}，讀到 {list(df.columns)}")

    def check(mask, message):
        if mask.any():
            raise ValueError(f"{path} 第 {df.index[mask][0] + 2} 列：{message}")

    for col in COLUMNS[:2]:
        check(~df[col].str.fullmatch("[0-9]+", na=False), f"{col} 不可留空且須為整數")
        try:
            df[col] = df[col].astype("Int64")
        except (ValueError, TypeError, OverflowError) as exc:
            raise ValueError(f"{path} {col} 超出整數範圍") from exc
    check(df.year < 1, "year 須為西元正整數")
    check(~df.month.between(1, 12), "month 須為 1 至 12")
    check(df.duplicated(COLUMNS[:2]), "年月重複")
    for col in COLUMNS[2:]:
        values = pd.to_numeric(df[col], errors="coerce")
        check((df[col].notna() & values.isna()) | values.abs().eq(float("inf")),
              f"{col} 須為有限數值或留空")
        df[col] = values.astype("Float64")
    check(df.rainfall_mm.lt(0).fillna(False), "rainfall_mm 不可為負數")
    return df


def collect_weather() -> pd.DataFrame:
    records = []
    base = "https://www.cwa.gov.tw/V8/C/C/Statistics/MonthlyData/MOD/"
    for year in range(2023, 2026):
        for month in range(1, 13):
            with urlopen(f"{base}{year}_{month}.html", timeout=60) as response:
                html = response.read().decode("utf-8")
            rows = [[re.sub("<[^>]*>", "", cell).strip() for cell in
                     re.findall(r"<t[hd]\b[^>]*>(.*?)</t[hd]>", row, re.S | re.I)]
                    for row in html.split("</tr>")]
            stations = [r for r in rows if r and r[0] == "臺南"]
            if len(stations) != 1 or len(stations[0]) < 5:
                raise ValueError(f"{year}-{month} 臺南站資料缺漏、重複或欄位異常")
            station = stations[0]
            rain = None if station[4] in ("", "T") else float(station[4])
            temp = float(station[1]) if station[1] else None
            records.append([year, month, temp, rain])
    return pd.DataFrame(records, columns=COLUMNS)


if __name__ == "__main__":
    from pathlib import Path
    path = Path(__file__).resolve().parent / "data" / "weather.csv"
    path.parent.mkdir(exist_ok=True)
    collect_weather().to_csv(path, index=False, encoding="utf-8")
