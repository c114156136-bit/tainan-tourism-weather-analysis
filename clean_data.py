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
