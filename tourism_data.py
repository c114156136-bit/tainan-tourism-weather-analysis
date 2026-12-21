# 臺南市觀光景點人潮與天氣關聯分析－觀光資料
# ========================================
# A：觀光資料蒐集及欄位整理（tourism_data.py）
# 本檔目前僅為小組規格備註，尚未實作。
# ========================================

# 一、負責功能
# 1. 尋找並記錄臺南市觀光景點每月遊客人次來源及網址。
# 2. 蒐集近三年約 5 個景點的月資料；景點名單依資料可得性確認後公告全組。
# 3. 記錄資料來源、取得日期、統計口徑、期間及轉換方式。
# 4. 將資料整理成 data/tourism.csv，不在本模組自行補造缺漏數值。

# 二、統一 CSV 欄位及順序
# attraction_name,year,month,visitors
# attraction_name：景點名稱，文字；同一景點名稱需保持一致。
# year：西元年整數。
# month：1–12 整數。
# visitors：該景點該月遊客人次，非負整數。
# 一列代表一個景點的一個月份；唯一鍵為 attraction_name + year + month。
# CSV 使用 UTF-8，不輸出索引欄；缺失值留空，不以 0 代替。

# 三、預定函式介面
# load_tourism_data(path) -> pandas.DataFrame
# path：CSV 檔案路徑。
# 回傳欄位及順序：attraction_name, year, month, visitors。
# 欄位不符、無法讀取或資料格式錯誤時，需提供清楚錯誤資訊。

# 四、跨組共同規則
# 年份及月份採西元年及 1–12 月，使用英文 snake_case 欄位名稱。
# 不得自行更改欄位、單位或景點名稱定義；資料異常先記錄並和 B 確認。


"""組員 A｜讀取標準 CSV，另提供 collect_tourism() 從官網重新蒐集。
2023-01 至 2025-12 觀旅局景點月報，下載日 2026-12-14。依年月順序記錄附件編號。
https://admin.twtainan.net/zh-tw/touriststatistics
總計欄移除千分位逗號後轉整數，空白保留缺值。總計含免費入場。奇美採人工計數器，關子嶺採自動車流監視，
七股及安平採門票數。赤崁樓從 2025-01 起由門票數改為門票數及電信數據，
保留原值，跨年比較須注意。年報附件 30812、31987、31907 核對均相符。
"""
from io import BytesIO
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from urllib.request import urlopen

import pandas as pd

COLUMNS = ['attraction_name', 'year', 'month', 'visitors']


def load_tourism_data(path) -> pd.DataFrame:
    """驗證欄位、數值及唯一鍵。保留空值，異常時回報原檔位置。"""
    try:
        df = pd.read_csv(path, encoding="utf-8", dtype="string",
                         keep_default_na=False, na_values=[""], skip_blank_lines=False)
    except (OSError, ValueError) as exc:
        raise ValueError(f"無法讀取 {path}，請檢查檔案路徑、權限及 UTF-8 CSV 格式。{exc}") from exc
    if list(df.columns) != COLUMNS or not isinstance(df.index, pd.RangeIndex):
        raise ValueError(f"{path} 每列須有四欄，順序為 {COLUMNS}，讀到 {list(df.columns)}")

    def check(mask, message):
        if mask.any():
            raise ValueError(f"{path} 第 {df.index[mask][0] + 2} 列：{message}")

    check(~df["attraction_name"].isin(SITES), f"景點名稱缺漏或不符合名單 {SITES}")
    for col in COLUMNS[1:]:
        check(df[col].notna() & ~df[col].str.fullmatch("[0-9]+"), f"{col} 須為非負整數")
        try:
            df[col] = df[col].astype("Int64")
        except (ValueError, TypeError, OverflowError) as exc:
            raise ValueError(f"{path} 欄位 {col} 超出整數範圍") from exc
    check(df["year"].isna() | (df["year"] < 1), "year 須為西元正整數")
    check(df["month"].isna() | ~df["month"].between(1, 12), "month 須為 1 至 12")
    check(df.duplicated(COLUMNS[:3]), "景點、年份及月份重複")
    return df


SITES = ["奇美博物館", "赤崁樓", "七股鹽山", "安平古堡", "關子嶺溫泉區"]
FILES = [29635, 29691, 29736, 29802, 29869, 29927, 29990, 30043, 30083, 30698, 30194, 30222, 31356, 30493, 30546, 30608, 30989, 30997, 31001, 31009, 31017, 30974, 31054, 31131, 31348, 31276, 31327, 31396, 31474, 31483, 31538, 32255, 31666, 31789, 31795, 31868]


def _rows(blob, ods):
    # 2023 年 4 至 6 月使用 ODS，其餘月份使用 XLSX。
    with ZipFile(BytesIO(blob)) as z:
        if ods:
            root = ET.fromstring(z.read("content.xml"))
            for row in root.findall(".//{*}table-row"):
                yield ["".join(c.itertext()) for c in row][:3]
        else:
            strings = ET.fromstring(z.read("xl/sharedStrings.xml"))
            labels = ["".join(t.text or "" for t in s.findall(".//{*}t")) for s in strings]
            root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
            for row in root.findall(".//{*}row"):
                cells = {}
                for cell in row:
                    value = cell.findtext("{*}v")
                    if value is not None:
                        cells[cell.get("r")[0]] = labels[int(value)] if cell.get("t") == "s" else value
                yield [cells.get(c, "") for c in "ABC"]


def collect_tourism() -> pd.DataFrame:
    records = []
    for i, number in enumerate(FILES):
        url = f"https://admin.twtainan.net/file/{number}/"
        with urlopen(url, timeout=60) as response:
            rows = list(_rows(response.read(), number in (29802, 29869, 29927)))
        for site in SITES:
            matches = [r for r in rows if r and r[0].strip() == site]
            if len(matches) != 1 or len(matches[0]) < 3:
                raise ValueError(f"{url} {site} 資料列缺漏、重複或缺少總計欄")
            value = matches[0][2].strip().replace(",", "")
            if value and not value.isdecimal():
                raise ValueError(f"{url} {site} 人次異常：{value}")
            records.append([site, 2023 + i // 12, i % 12 + 1, int(value) if value else pd.NA])
    return pd.DataFrame(records, columns=COLUMNS).astype({"visitors": "Int64"})


if __name__ == "__main__":
    from pathlib import Path
    path = Path(__file__).resolve().parent / "data" / "tourism.csv"
    path.parent.mkdir(exist_ok=True)
    collect_tourism().to_csv(path, index=False, encoding="utf-8")
