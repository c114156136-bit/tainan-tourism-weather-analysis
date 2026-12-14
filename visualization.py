# 臺南市觀光景點人潮與天氣關聯分析－資料視覺化
# ========================================
# D：資料視覺化（visualization.py）
# 本檔目前僅為小組規格備註，尚未實作。
# ========================================

# 一、負責功能
# 1. 使用 Matplotlib 將 C 提供的統計結果及整合資料製作圖表。
# 2. 圖表標題、座標軸及圖例使用繁體中文；單位需標示清楚。
# 3. 建立輸出目錄 charts/，圖表以 PNG 儲存，不覆寫原始 CSV。

# 二、預定函式介面
# create_charts(data, results, output_dir) -> list[pathlib.Path]
# data：B 輸出的整合資料 DataFrame。
# results：C 的 analyze_data(data) 回傳字典。
# output_dir：圖表輸出資料夾，主程式傳入專案根目錄下的 charts/。
# 回傳：依序回傳產生的圖檔路徑清單。

# 三、統一圖表規格
# 1. 景點總人次長條圖：使用 results["attraction_totals"]。
#    檔名 visitors_by_attraction.png。
# 2. 年月人次折線圖：使用 results["monthly_totals"]，按年月排序。
#    檔名 monthly_visitor_trend.png。
# 3. 降雨量與遊客人次散佈圖：使用 data 中的 rainfall_mm、visitors。
#    檔名 rainfall_vs_visitors.png；缺少任一值的列不繪製。
# 4. 人次單位統一標示為「人次」，降雨量單位標示為「毫米」。
# 5. 不可用圖表暗示因果；資料為空或不足時需清楚處理，不可輸出誤導圖表。
