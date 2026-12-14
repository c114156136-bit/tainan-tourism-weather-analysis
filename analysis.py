# 臺南市觀光景點人潮與天氣關聯分析－統計分析
# ========================================
# C：統計分析（analysis.py）
# 本檔目前僅為小組規格備註，尚未實作。
# ========================================

# 一、負責功能
# 1. 比較各景點總人次。
# 2. 分析月份人潮及每年人次變化。
# 3. 分析每月平均氣溫、降雨量與遊客人次的相關性。
# 4. 提供固定欄位的結果給 D 製作圖表。
# 5. 清楚註明相關性不代表因果關係；不把缺失值當作 0。

# 二、預定函式介面
# analyze_data(data) -> dict[str, pandas.DataFrame]
# data 必須符合整合資料欄位及順序：
# attraction_name, year, month, visitors, average_temperature_c, rainfall_mm。
# 回傳字典的鍵固定如下，供 D 呼叫；不可自行改名：
#
# attraction_totals：欄位 attraction_name, total_visitors。
#   依景點加總遊客人次。
# monthly_totals：欄位 year, month, total_visitors。
#   依年、月加總人次，按 year、month 由小至大排列。
# yearly_totals：欄位 year, total_visitors。
#   依年份加總人次，按 year 由小至大排列。
# weather_correlations：欄位 weather_factor, pearson_r。
#   weather_factor 固定為 average_temperature_c 或 rainfall_mm；
#   pearson_r 為該天氣欄位與 visitors 的 Pearson 相關係數。
#
# 三、統一統計規則
# 1. 景點總人次、年月總人次及年度總人次均加總 visitors。
# 2. 相關係數分別以 visitors 與平均氣溫、visitors 與降雨量計算。
# 3. 每次相關係數只使用該兩欄都有有效值的資料列。
# 4. 有效資料不足或欄位無變化而無法計算時，明確回傳缺失值，不可偽造 0。
