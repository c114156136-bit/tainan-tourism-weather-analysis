# 臺南市觀光景點人潮與天氣關聯分析系統 — C 組員

本包為 C 組員可獨立測試的成果，不是四人合併後的正式專案。所有 demo 資料為程式生成，不能當作政府資料或研究結果。正式交付給 D 的 Python 模組只有 `analysis.py`；`preview.py` 為個人測試用，不列入老師規定的 1 主 + 3 副程式。

## 1. VS Code 執行
在 VS Code 選擇「開啟資料夾」，開啟本資料夾，再開啟終端機。

```bash
python -m pip install -r requirements.txt
python analysis.py
python preview.py
```
若 Windows 使用 `py` 指令，請將 `python` 改成 `py`。若 `pip` 找不到套件，檢查 VS Code 選擇的 Python 解譯器。`analysis.py` 本身僅需 pandas、numpy；預覽另需 PyQt6、Matplotlib。

## 2. 使用正式資料
向 B 取得 `final_data.csv`，放在 `data/` 資料夾。欄位須如下（實際景點由 A/B 確定）：
`attraction,category,year,month,visitors,station_id,temperature,rainfall`。
每景點每年月一筆；年份西元 2023–2025，月份 1–12，氣溫 °C、雨量 mm；缺失值留空，不可用零代替。檔案 UTF-8 或 UTF-8 BOM。若 B 要使用不同欄位或期間，先共同修改資料契約。測試資料不要覆蓋正式資料。

```bash
python analysis.py --input data/final_data.csv
```
輸出在 `output/formal/`；預設測試輸出在 `output/demo/`。也可在 `preview.py` 點選「載入 CSV」，切換年份、景點及圖表。匯出功能是當前篩選結果，建議存不同資料夾。

## 3. D 組員整合方式
D 的 `main.py` 使用 PyQt6，透過 B 的查詢函式取得 DataFrame，再呼叫 C：

```python
from data_processing import query_data
from analysis import run_all_analysis, correlation_matrix

df = query_data()  # B 的共同契約：回傳 DataFrame
results = run_all_analysis(df)
summary = results['attraction_summary']
correlation = results['correlation_results']
# 選定景點後取得矩陣
# matrix = correlation_matrix(df, selected_attraction)
```
`run_all_analysis` 不會開啟視窗、不會寫檔、不會連線；傳入篩選過的 DataFrame 即可重新分析。只需匯入 analysis.py，不需要匯入 preview.py。D 若需要同時顯示年度成長率與當年篩選結果，年度成長率應以未限制年份且涵蓋完整月份的資料另外計算，不能使用只含單一年度的 DataFrame。排名只在各景點有效年月一致時計算；不完整年度總量標記 complete_year=False。五景點共同人次是人次加總，不代表不重複訪客人數。

## 4. 統計結果字典契約（亦為輸出 CSV 檔名）
| key | 內容及主要欄位 |
|---|---|
| attraction_summary | attraction, category, total_visitors, average_visitors, median_visitors, min_visitors, max_visitors, std_visitors, valid_months, rows, cv_pct, rank, comparable_periods |
| descriptive_statistics | 同上但不含 rank/comparable_periods |
| monthly_summary | attraction, category, year, month, visitors, temperature, rainfall |
| monthly_average | attraction, month, average_visitors, valid_years |
| yearly_summary | attraction, year, total_visitors, valid_months, complete_year, growth_rate_pct |
| peak_offpeak | attraction, month, average_visitors, valid_years, peak, offpeak |
| correlation_results | attraction, category, factor, pearson_r, valid_pairs |
| correlation_comparison | correlation_results 欄位加 abs_r，按氣象因素與相關絕對值排序 |
| seasonal_summary | attraction, season, average_visitors, valid_months |
| rainfall_comparison | attraction, rainfall_group, threshold_mm, valid_months, average_visitors |
| category_comparison | category, factor, mean_r, valid_attractions, min_r, max_r |
| travel_reference | attraction, month, average_visitors, average_rainfall, valid_visitor_years, valid_rainfall_years |

`correlation_matrix(df, attraction)` 另回傳三欄（temperature、rainfall、visitors）的 Pearson 矩陣，供 D 使用 Seaborn heatmap 或 Matplotlib imshow；每個配對至少 3 筆資料且需有變異。`export_results(results, output_dir)` 可寫出 CSV（UTF-8 BOM）。

## 5. 老師講義對照
- Week 5 資料清洗基礎：第14–15頁（CSV）、第21頁（sort_values）、第26–27頁（groupby / agg）、第39頁（風速資料統計、依年月分組）。
- Week 6 資料清洗進階：第3–5頁（缺失值、dropna）。
- Week 7 資料可視化基礎：第5頁（各種圖表）、第16–20頁（長條圖）、第27–29頁（折線圖）、第44–45頁（散點圖）。
- Week 8 資料可視化進階：第22頁（corr、heatmap）。PyQt6 嵌入 Matplotlib 為老師新增要求所需的額外實作，不是上述講義中的直接範例。

## 6. 研究方法與限制
標準差採母體描述性定義 ddof=0，CV 為標準差 / 平均值 × 100%；平均值為零時不計 CV。年度成長率須兩個相鄰年度均有 12 個有效月份且前期總人次大於零。相關係數以各景點有效成對月份計算，不合併五景點重複氣象觀測。高低雨量以每景點有效配對月份的雨量中位數切分，不是官方雨量級距。四季以月份分類，冬季包括12、1、2月，僅作跨年月份平均。景點類型比較是各景點相關係數的描述性平均，不做推論檢定；若類型只有一個景點不能推廣至整類景點。旺淡季若有效年數不同應謹慎解讀。相關不等於因果，季節、假日、活動、景點整修、測站代表性及缺失值均可能影響結果；不能將歷史月份參考當作預測。

## 7. 驗收狀態
已在本環境執行分析程式和 15 項統計/輸入檢查；preview.py 語法編譯通過，但本環境未安裝 PyQt6，GUI 尚未實際運行，須在 Windows 電腦驗證。未取得 A/B 正式資料，亦未測試整組串接。詳見 docs/C_testing.md。提交前刪除/分離 demo 成果，不可在正式報告引用。使用者須保留先前及之後所有 AI 提示詞。
