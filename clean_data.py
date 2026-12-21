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
import pandas as pd
from pathlib import Path

# 找到觀光資料檔案
BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "data" / "tourism.csv"

# 讀取觀光資料
df = pd.read_csv(file_path)

# 顯示前五筆資料
print("前五筆觀光資料：")
print(df.head())

# 顯示資料總筆數
print("資料總筆數：", len(df))

# 顯示欄位名稱
print("欄位名稱：", df.columns.tolist())
print("\n各欄位缺失值數量：")
print(df.isna().sum())
print("\n包含缺失值的資料：")
print(df[df.isna().any(axis=1)])
# 第三步：檢查重複資料

# 檢查完全相同的資料列
print("\n完全重複的資料筆數：")
print(df.duplicated().sum())

# 檢查同一景點、年份、月份是否重複
duplicate_data = df[df.duplicated(
    subset=["attraction_name", "year", "month"],
    keep=False
)]

print("\n同一景點、年份、月份的重複資料：")
print(duplicate_data)

print("\n重複資料筆數：", len(duplicate_data))
# 第四步：統一觀光資料格式

# 景點名稱去除前後空白
df["attraction_name"] = df["attraction_name"].str.strip()

# 年份、月份、遊客人數轉換成數字
df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["month"] = pd.to_numeric(df["month"], errors="coerce")
df["visitors"] = pd.to_numeric(df["visitors"], errors="coerce")

# 檢查轉換後是否產生缺失值
print("\n格式轉換後的缺失值：")
print(df.isna().sum())

# 顯示資料型態
print("\n各欄位資料型態：")
print(df.dtypes)

# 顯示整理後前五筆
print("\n格式整理後的觀光資料：")
print(df.head())
# 第五步：檢查觀光資料是否合理

# 查看資料包含哪些年份
print("\n資料年份：")
print(sorted(df["year"].unique()))

# 查看資料包含哪些景點
print("\n景點名稱：")
print(df["attraction_name"].unique())

# 檢查月份是否超出 1～12
invalid_month = df[~df["month"].between(1, 12)]

print("\n月份不合理的資料：")
print(invalid_month)

# 檢查遊客人數是否小於 0
invalid_visitors = df[df["visitors"] < 0]

print("\n遊客人數不合理的資料：")
print(invalid_visitors)

# 檢查每個景點、每年有幾筆月份資料
print("\n各景點每年的資料筆數：")
print(df.groupby(["attraction_name", "year"]).size())
# 第六步：確認每個景點每年都有 1～12 月
print("\n各景點每年缺少的月份：")
for (attraction, year), group in df.groupby(["attraction_name", "year"]):
    months = set(group["month"])
    missing_months = sorted(set(range(1, 13)) - months)
    print(attraction, year, "缺少月份：", missing_months)

# 第七步：儲存清理後的觀光資料
output_path = BASE_DIR / "data" / "tourism_clean.csv"
df = df.sort_values(["attraction_name", "year", "month"])
df.to_csv(output_path, index=False, encoding="utf-8-sig")
print("\n觀光資料清理完成！")
print("儲存位置：", output_path)
print("整理後資料筆數：", len(df))

# 第二部分：天氣資料清理

# 1. 讀取天氣資料
weather_path = BASE_DIR / "data" / "weather.csv"

weather_df = pd.read_csv(weather_path)

print("\n========== 天氣資料清理 ==========")

print("\n前五筆天氣資料：")
print(weather_df.head())

print("\n天氣資料總筆數：", len(weather_df))

print("\n天氣資料欄位：")
print(weather_df.columns.tolist())

# 2. 檢查缺失值

print("\n各欄位缺失值數量：")
print(weather_df.isna().sum())

print("\n包含缺失值的資料：")
print(weather_df[weather_df.isna().any(axis=1)])


# 3. 檢查重複資料

print("\n完全重複的資料筆數：")
print(weather_df.duplicated().sum())

# 檢查同一年、同一月份是否重複
duplicate_weather = weather_df[
    weather_df.duplicated(
        subset=["year", "month"],
        keep=False
    )
]

print("\n同一年、月份的重複資料：")
print(duplicate_weather)


# 4. 統一資料格式

# 年份轉換成數字
weather_df["year"] = pd.to_numeric(
    weather_df["year"],
    errors="coerce"
)

# 月份轉換成數字
weather_df["month"] = pd.to_numeric(
    weather_df["month"],
    errors="coerce"
)

# 平均氣溫轉換成數字
weather_df["average_temperature_c"] = pd.to_numeric(
    weather_df["average_temperature_c"],
    errors="coerce"
)

# 降雨量轉換成數字
weather_df["rainfall_mm"] = pd.to_numeric(
    weather_df["rainfall_mm"],
    errors="coerce"
)

print("\n格式轉換後的缺失值：")
print(weather_df.isna().sum())

print("\n各欄位資料型態：")
print(weather_df.dtypes)

# 5. 檢查不合理資料
# 檢查月份是否介於 1～12
invalid_month = weather_df[
    ~weather_df["month"].between(1, 12)
]

print("\n月份不合理的資料：")
print(invalid_month)

# 檢查降雨量是否小於 0
invalid_rainfall = weather_df[
    weather_df["rainfall_mm"] < 0
]

print("\n降雨量不合理的資料：")
print(invalid_rainfall)

# 檢查氣溫是否有需要確認的數值
# -10～45 度是本次用來標記異常的檢查範圍
# 超出範圍不代表一定錯誤，需要核對來源
invalid_temperature = weather_df[
    ~weather_df["average_temperature_c"].between(-10, 45)
]

print("\n需要確認的氣溫資料：")
print(invalid_temperature)

# 6. 檢查年份與月份完整性
print("\n天氣資料包含的年份：")
print(sorted(weather_df["year"].dropna().unique()))

print("\n各年份的資料筆數：")
print(weather_df.groupby("year").size())

print("\n各年份缺少的月份：")

for year, group in weather_df.groupby("year"):

    months = set(group["month"].dropna())

    missing_months = sorted(
        set(range(1, 13)) - months
    )

    print(year, "缺少月份：", missing_months)


# 7. 最後檢查並儲存資料

# 確認必要欄位沒有缺失值
required_columns = [
    "year",
    "month",
    "average_temperature_c",
    "rainfall_mm"
]

has_missing = weather_df[["year", "month", "average_temperature_c"]].isna().any().any()

# 確認年份、月份都是整數
valid_year_month = (
    weather_df["year"].notna().all()
    and weather_df["month"].notna().all()
    and (weather_df["year"] % 1 == 0).all()
    and (weather_df["month"] % 1 == 0).all()
)

# 確認研究期間是 2023～2025 年
valid_years = weather_df["year"].between(2023, 2025).all()

# 確認月份正確
valid_months = weather_df["month"].between(1, 12).all()

# 確認沒有負數降雨量
valid_rainfall = (weather_df["rainfall_mm"].dropna() >= 0).all()

# 確認沒有重複的年月
has_duplicates = weather_df.duplicated(
    subset=["year", "month"]
).any()

# 確認三年每個月份都有資料
expected_months = {
    (year, month)
    for year in range(2023, 2026)
    for month in range(1, 13)
}

actual_months = set(
    zip(weather_df["year"], weather_df["month"])
)

complete_months = actual_months == expected_months

# 只有通過檢查才輸出
if (
    not has_missing
    and valid_year_month
    and valid_years
    and valid_months
    and valid_rainfall
    and not has_duplicates
    and complete_months
):

    weather_df["year"] = weather_df["year"].astype(int)
    weather_df["month"] = weather_df["month"].astype(int)

    weather_df = weather_df.sort_values(
        ["year", "month"]
    )

    output_weather = BASE_DIR / "data" / "weather_clean.csv"

    weather_df.to_csv(
        output_weather,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n========== 天氣資料清理完成 ==========")
    print("儲存位置：", output_weather)
    print("整理後資料筆數：", len(weather_df))

else:
    print("\n天氣資料仍有需要處理的問題。")
    print("暫時不輸出 weather_clean.csv。")
    print("請查看上面的檢查結果。")

# 第三部分：觀光資料與天氣資料整合


# 1. 讀取清理完成的資料
tourism_clean = pd.read_csv(
    BASE_DIR / "data" / "tourism_clean.csv"
)

weather_clean = pd.read_csv(
    BASE_DIR / "data" / "weather_clean.csv"
)

print("\n========== 資料整合 ==========")

print("觀光資料筆數：", len(tourism_clean))
print("天氣資料筆數：", len(weather_clean))


# 2. 依照年份、月份合併資料

final_df = pd.merge(
    tourism_clean,
    weather_clean,
    on=["year", "month"],
    how="left",
    validate="many_to_one",
    indicator=True
)

print("\n合併結果檢查：")
print(final_df["_merge"].value_counts())

# 確認每筆觀光資料都有對應的天氣月份
if not final_df["_merge"].eq("both").all():
    raise ValueError("部分觀光資料找不到對應的天氣月份！")

final_df = final_df.drop(columns=["_merge"])

print("\n合併後資料筆數：", len(final_df))


# 3. 檢查整合結果

print("\n整合後前五筆資料：")
print(final_df.head())

print("\n整合後欄位名稱：")
print(final_df.columns.tolist())

print("\n各欄位缺失值數量：")
print(final_df.isna().sum())

# 檢查合併後是否出現重複紀錄
duplicate_final = final_df.duplicated(
    subset=["attraction_name", "year", "month"]
).sum()

print("\n重複紀錄數量：", duplicate_final)


# 4. 確認資料筆數沒有異常

if len(final_df) != len(tourism_clean):
    raise ValueError("合併後資料筆數異常！")

if duplicate_final != 0:
    raise ValueError("合併後出現重複紀錄！")

# 降雨量允許缺失，其他必要欄位不能缺失
required_final = [
    "attraction_name",
    "year",
    "month",
    "visitors",
    "average_temperature_c"
]

if final_df[required_final].isna().any().any():
    raise ValueError("整合後有必要欄位缺失！")


# 5. 整理欄位順序

final_df = final_df[
    [
        "attraction_name",
        "year",
        "month",
        "visitors",
        "average_temperature_c",
        "rainfall_mm"
    ]
]

final_df = final_df.sort_values(
    ["attraction_name", "year", "month"]
)


# 6. 輸出最終資料

output_final = BASE_DIR / "data" / "final_data.csv"

final_df.to_csv(
    output_final,
    index=False,
    encoding="utf-8-sig"
)

print("\n========== 資料整合完成 ==========")
print("儲存位置：", output_final)
print("最終資料筆數：", len(final_df))
print("降雨量缺失筆數：", final_df["rainfall_mm"].isna().sum())
