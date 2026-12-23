# C 組員：統計分析交付說明（共同規格相容版）

## 1. 這次更新
- 正式模組：analysis.py。直接替換 C 分支上舊版 analysis.py，勿覆蓋其他人的程式。
- 依共同 README，正式輸入六欄：attraction_name,year,month,visitors,average_temperature_c,rainfall_mm。
- 支援舊版 attraction/temperature/rainfall 命名；不強制 category 或 station_id，不擅自補測站代碼或分類。
- 研究期間使用 A 實際資料的 2023–2025 年。空值不補零，重複景點年月與不合法資料直接回報。
- 保留原本進階分析；analyze_data() 與 run_all_analysis() 分開，避免變更小組約定四個回傳鍵。
- 不包含其他組員的爬蟲、清理、資料庫、PyQt6 畫面或主程式。

## 2. D 必須使用的共用介面
```python
from analysis import analyze_data, run_all_analysis, correlation_matrix

results = analyze_data(final_data)  # B 的 clean_and_merge() 回傳 DataFrame
advanced = run_all_analysis(final_data)  # 選用的進階分析
matrix = correlation_matrix(final_data, "奇美博物館")  # 單一景點熱力圖
```
analyze_data() 嚴格回傳四項，不附加別名欄位：
| 鍵 | 欄位（順序一致） |
|---|---|
| attraction_totals | attraction_name, total_visitors |
| monthly_totals | year, month, total_visitors |
| yearly_totals | year, total_visitors |
| weather_correlations | weather_factor, pearson_r |

weather_factor 為 average_temperature_c 或 rainfall_mm。這兩個相關係數依共同 README 定義直接使用全體有效「景點－月」資料列。共同氣象資料同月重複五次，且景點規模不同，不宜視為獨立樣本做推論或宣稱因果。更具研究價值的結果是進階分析逐景點相關係數及有效月份數。

## 3. 進階分析（舊版結果欄位均保留）
| 鍵 | 內容 |
|---|---|
| attraction_summary | 景點總人次、平均、中位、極值、母體標準差、CV、有效月份、排名及可比性 |
| descriptive_statistics | 描述性統計（不含排名及可比性） |
| monthly_summary | 景點、類型、年月、遊客人次、氣溫及降雨量 |
| monthly_average | 各景點跨年度曆月平均、有效年數 |
| group_monthly_average | 五景點各曆月總人次的跨年平均（只納入所選景點皆有人次資料的月份） |
| yearly_summary | 景點年度人次、有效月份、完整年度、年成長率 |
| peak_offpeak | 各景點跨年度曆月旺淡季及有效年數 |
| correlation_results | 景點、類型、因素、Pearson r、有效配對數 |
| correlation_comparison | 各景點相關係數、絕對值排序 |
| seasonal_summary | 四季平均及有效月份 |
| rainfall_comparison | 以各景點有效配對月份雨量中位數分組之平均人次 |
| category_comparison | 已確認類型中各景點的 r 之描述性平均、有效景點數、最小及最大值 |
| travel_reference | 歷史曆月平均人次、平均雨量、各有效年數，不作預測 |

進階結果仍使用舊欄位 attraction、temperature、rainfall 等；四個共用結果則嚴格使用共同 README 命名，D 可自由選用。所有結果都是 DataFrame，主程式匯入時不開視窗、不寫檔、不執行爬蟲。

### 景點類型
A/B 共同六欄目前未包含景點分類。因此沒有經確認的分類時，其餘分析照常執行，category_comparison 會是空表，避免自行假定分類。小組確認分類後，D 可將實際景點及類型的字典傳進 run_all_analysis(final_data, category_map=confirmed_categories)，或將同樣字典存成 JSON 並用命令列 --categories 路徑。也接受有 category 欄的 DataFrame。不需要 B 修改正式六欄格式。少量景點的類型比較僅為描述性分析。

## 4. D 現有圖表程式需要修正的三處（由 D 修改）
目前上傳的 visualization(3).py 與共同規格有以下差異：
- attraction["attraction"] 改為 attraction["attraction_name"]
- attraction["visitors"] 改為 attraction["total_visitors"]
- monthly["visitors"] 改為 monthly["total_visitors"]

原本的 rainfall_mm、visitors 散佈圖是讀取整合資料，無須因共用輸出改名。以上修正是在 D 檔案的暫存副本測試成功，沒有修改原檔。D 仍須依老師要求完成 PyQt6 主視窗與整合；PyQt6、Matplotlib、Pandas、NumPy 的共用套件清單由 D 維護。

## 5. C 如何在 VS Code 測試
在專案根目錄的終端機：
```bash
python -m pip install pandas numpy
python analysis.py --self-test
```
取得 B 確認的六欄正式 data/final_data.csv 後：
```bash
python analysis.py --input data/final_data.csv --output output/formal
```
將產生 4 份共用結果及 13 份進階結果（共 17 份 CSV）。若類型未確認，category_comparison.csv 僅有標題。正式資料為空時，程式明確拒絕執行。勿用未經 B 確認的資料當正式研究成果。

## 6. 本次實際測試紀錄（2026-12-19）
環境：Python 3.12.16、Pandas 2.2.3、NumPy 2.3.5（小組約定 Python 3.11，仍需組員在正式環境再測）。
| 測試輸入／項目 | 預期 | 實際 | 結果 |
|---|---|---|---|
| 內建模擬資料 1000、2000、3000 | 總和6000、均值2000、母體標準差約816.50 | 符合 | 通過 |
| 模擬氣溫10/20/30、雨量30/20/10 | r=+1、-1 | 符合 | 通過 |
| 缺值、常數、重複鍵、空篩選、缺月與成長率、舊欄名 | 正確拒絕或保留缺失；完整同比20% | 符合 | 通過 |
| 原始 tourism(3).csv 和 weather(3).csv，使用 A 的載入函式 | 180、36筆 | 180、36筆 | 通過 |
| 暫存左連接兩個資料來源 | 180筆，25列雨量缺值（5個月份各5景點） | 符合 | 通過 |
| 暫存資料呼叫 analyze_data | 5個景點、36個年月、3年度；4個鍵與欄位一致 | 符合 | 通過 |
| 暫存資料逐景點 Pearson | 氣溫36配對、降雨31配對，不補零 | 符合 | 通過 |
| 暫存資料執行 CLI | 輸出17個CSV | 17份 | 通過 |
| 目前 D 的 visualization(3).py | 遵守共同規格 | 原始碼 KeyError('attraction') | 待 D 修正 |
| D 暫存副本修正上列三處 | 產生三張 PNG | 3張 | 通過（非正式 D 版本） |

未完成：B 的正式 final_data.csv 仍僅有標題；未驗證官方資料來源原始文件及 B 清理結果；未於組員本機啟動 PyQt6；未進行完整小組整合。赤崁樓在 2025 年改變統計口徑（A 程式註解），跨年分析須註明，不能把人次變化全歸因於天氣。單一測站亦非各景點實測。保留所有 AI 提示詞及實際測試操作紀錄。
