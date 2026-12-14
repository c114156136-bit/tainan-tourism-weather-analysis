# 臺南市觀光景點人潮與天氣關聯分析

## 一、專題介紹
以臺南市約 5 個觀光景點為對象，整理近三年月觀光人次與天氣資料，進行資料整合、統計分析及視覺化。本 Repository 目前只放置小組分工、檔案用途及共同規格；尚未實作功能，也沒有實際觀光或天氣資料。

## 二、開發環境
- Python：3.11
- Pandas：資料整理及分析
- Matplotlib：資料視覺化
- CSV：交換及儲存資料
- 開發工具：VS Code
- 版本管理：GitHub

套件統一依照 `requirements.txt` 安裝。需要新增或更換套件時，先和 D 確認並同步更新此檔案。

## 三、四人分工
- A：`tourism_data.py`、`weather_data.py`、`data/tourism.csv`、`data/weather.csv`（觀光及天氣資料來源、蒐集與欄位整理）
- B：`clean_data.py`、`data/final_data.csv`（清理、檢查及資料整合）
- C：`analysis.py`（統計分析及分析結果格式）
- D：`main.py`、`visualization.py`、`requirements.txt`（主程式流程、圖表及整合）

各檔案的工作內容及預定函式介面，請查看該檔案最上方的註解。`README.md` 由全組共同維護；修改共用欄位或介面規格前先通知全組，並由 D 更新文件。

## 四、共同資料格式
1. 檔案編碼統一使用 UTF-8；CSV 不輸出 Pandas 索引欄。
2. 欄位名稱統一使用英文 `snake_case`，不可自行翻譯、改名或增加未討論的必要欄位。
3. 年份使用西元年整數，月份使用 1–12 整數；月份資料一律以「年份＋月份」代表。
4. 觀光資料每列代表一個景點的一個月份；`attraction_name + year + month` 必須唯一。
5. 天氣資料每列代表一個月份；`year + month` 必須唯一。天氣資料來源、測站或代表區域由 A 記錄，分析期間不可任意混用不同定義。
6. `visitors` 為非負整數，單位為人次；`average_temperature_c` 單位為攝氏度；`rainfall_mm` 單位為毫米，皆使用數值欄位。
7. 缺失值留空，不可用 0 代替；0 表示實際觀測為零。分析相關係數時使用該項分析所需欄位皆有值的資料列。
8. 發現重複鍵、異常值或欄位定義不一致時，先記錄並回報，不可自行任意刪除或改值。資料來源、下載日期、統計口徑及任何轉換方式由 A/B 記錄於程式註解或來源說明。

## 五、統一 CSV 欄位
- `data/tourism.csv`：`attraction_name,year,month,visitors`
- `data/weather.csv`：`year,month,average_temperature_c,rainfall_mm`
- `data/final_data.csv`：`attraction_name,year,month,visitors,average_temperature_c,rainfall_mm`

整合資料以觀光資料為主表，依 `year + month` 左連接天氣資料；沒有對應天氣值時保留觀光資料列，天氣欄位留空。三份 CSV 目前只有欄位標題，不含範例或實際資料。

## 六、統一程式介面
- A：`load_tourism_data(path) -> pandas.DataFrame`、`load_weather_data(path) -> pandas.DataFrame`。輸入 CSV 欄位必須符合上述規格。
- B：`clean_and_merge(tourism, weather) -> pandas.DataFrame`。輸出欄位及順序必須與 `data/final_data.csv` 一致。
- C：`analyze_data(data) -> dict[str, pandas.DataFrame]`。回傳鍵固定為 `attraction_totals`、`monthly_totals`、`yearly_totals`、`weather_correlations`；各結果欄位詳見 `analysis.py`。
- D：`create_charts(data, results, output_dir) -> list[pathlib.Path]`。使用 B 的整合資料及 C 的分析結果，輸出圖表檔案路徑。
- D：`main.py` 負責依序呼叫 A、B、C、D 的介面，不在主程式重複實作各模組功能。

函式名稱、參數、回傳型別、回傳欄位及欄位順序都屬共用規格；需要調整時先通知相關組員並同步更新所有文件及呼叫端。

## 七、統一分析與圖表定義
1. 景點總人次：依景點加總 `visitors`。
2. 月份趨勢：依月份彙整跨年度平均月人次；另以年份、月份呈現每月總人次，避免把不同年份混成同一時間序列。
3. 年度趨勢：依年份加總 `visitors`。
4. 天氣關聯：分別計算平均氣溫、降雨量與 `visitors` 的 Pearson 相關係數；相關性不代表因果關係。
5. 圖表預定為景點總人次長條圖、年月人次折線圖、降雨量與人次散佈圖；圖檔放入 `charts/`，不可提交含個人或未核實資料的圖表。

## 八、GitHub 合作規則
1. 各組員使用自己的分支開發，不直接修改 `main`。
2. 修改前先確認負責檔案及共用規格；不要覆蓋其他組員尚未合併的工作。
3. 完成後自行檢查，再 Commit、Push 並提出 Pull Request，由 D 協助整合。
4. Pull Request 說明修改內容、涉及檔案及尚未完成事項。
5. 不提交個人環境、快取、臨時檔案或未取得授權的資料。

## 九、程式交付規定
1. 先依本文件及檔案註解實作自己負責的部分。
2. 交付前確認 CSV 欄位、函式介面及整合規格沒有自行變更。
3. 資料來源、缺漏及清理決策需可追溯；未完成事項明確註記。
4. 提出 Pull Request 後由組員共同確認整合結果。
