# 臺南市觀光景點人潮與天氣關聯分析

## 一、專題簡介
本專題以臺南市五個觀光景點為研究對象，使用 2023 至 2025 年每月觀光人次及歷史天氣資料，分析不同景點、月份、年度的人潮變化，以及平均氣溫、降雨量與遊客人次之間的關聯。

本專題以 Python 資料分析為核心，並使用 PyQt6 建立桌面操作介面，方便使用者篩選景點與年份、切換圖表及查看統計結果。圖形介面是分析成果的操作方式，並非取代資料分析流程。

## 二、開發環境與套件
- Python 3.10 以上（建議 Python 3.11）
- PyQt6：桌面圖形介面
- Pandas、NumPy：資料處理及統計
- Matplotlib：圖表繪製
- CSV：資料儲存
- Visual Studio Code：程式編輯及執行
- GitHub：版本管理及組員協作

安裝套件：

```powershell
python -m pip install -r requirements.txt
```

## 三、專案架構

```text
tainan-tourism-weather-analysis-main/
├─ main.py                 # D：PyQt6 主視窗及整體流程
├─ tourism_data.py         # A：觀光資料讀取
├─ weather_data.py         # A：天氣資料讀取
├─ clean_data.py           # B：資料清理與整合
├─ analysis.py             # C：統計分析及相關係數
├─ visualization.py        # D：輸出統計圖表
├─ requirements.txt        # 套件清單
├─ data/
│  ├─ tourism.csv          # 原始觀光資料（180 筆）
│  ├─ weather.csv          # 原始天氣資料（36 筆）
│  └─ final_data.csv       # B 整合後資料（180 筆）
└─ charts/                 # 執行後輸出的 PNG 圖表
```

## 四、模組整合流程
1. A：`tourism_data.load_tourism_data()` 讀取 `tourism.csv`；`weather_data.load_weather_data()` 讀取 `weather.csv`。
2. B：`clean_data.clean_and_merge(tourism, weather)` 檢查欄位、格式、缺失值、重複鍵及異常數值，再依 `year`、`month` 左連接。
3. B：輸出 `data/final_data.csv`，共同欄位為 `attraction_name`、`year`、`month`、`visitors`、`average_temperature_c`、`rainfall_mm`。
4. C：`analysis.analyze_data(final_data)` 回傳 `attraction_totals`、`monthly_totals`、`yearly_totals`、`weather_correlations`。
5. D：`visualization.create_charts()` 輸出四張統計圖；`MainWindow` 提供篩選、圖表切換及統計結果。

## 五、圖表與介面功能

### 圖表輸出
- `visitors_by_attraction.png`：五個景點總人次比較，縱軸以百萬人次呈現。
- `monthly_visitor_trend.png`：2023–2025 年每月總遊客人次折線圖。
- `temperature_vs_visitors.png`：平均氣溫與遊客人次散佈圖。
- `rainfall_vs_visitors.png`：降雨量與遊客人次散佈圖。

### PyQt6 操作介面
- 景點篩選：全部景點或指定景點。
- 年份篩選：全部年份、2023、2024 或 2025。
- 圖表切換：景點總人次、年月趨勢、年度比較、氣溫散佈、降雨散佈。
- 統計卡片：篩選後總人次、平均每月人次、最高單月總人次、有效月份數。
- 統計結果：顯示平均氣溫及降雨量與遊客人次的 Pearson 相關係數。

## 六、執行方式
在 VS Code 開啟本專案資料夾，確認終端機目前位置就是含有 `main.py` 與 `requirements.txt` 的資料夾，再執行：

```powershell
python -m pip install -r requirements.txt
python main.py
```

注意：如果解壓縮後外層資料夾內還有一層 `tainan-tourism-weather-analysis-main`，請先進入內層資料夾再執行指令。

## 七、系統測試操作說明

本專題採用人工操作方式進行系統測試，不另外提供自動測試程式。

### 7.1 啟動介面測試

```powershell
python main.py
```

預期結果：成功開啟 PyQt6 主視窗，且不出現資料載入錯誤視窗。

### 7.2 景點篩選測試
1. 景點選擇「全部景點」，確認長條圖顯示五個景點。
2. 改選「赤崁樓」，確認圖表及統計卡片更新為該景點資料。
3. 再改選其他景點，確認不會沿用前一個景點的統計結果。

### 7.3 年份篩選測試
1. 年份選擇「全部年份」，確認呈現 2023–2025 年資料。
2. 改選「2023」，確認年月折線圖只顯示 2023 年。
3. 依序測試 2024、2025，確認圖表與統計數字會跟著更新。

### 7.4 組合篩選測試
1. 景點選「奇美博物館」。
2. 年份選「2024」。
3. 確認畫面只使用奇美博物館 2024 年資料。
4. 將條件改回全部景點及全部年份，確認資料恢復。

### 7.5 圖表切換測試
依序切換五種圖表：
1. 景點總人次長條圖。
2. 年月人次折線圖。
3. 年度人次比較圖。
4. 平均氣溫與人次散佈圖。
5. 降雨量與人次散佈圖。

確認每張圖表的標題、座標軸名稱及單位正確。氣溫散佈圖的橫軸為 °C；降雨散佈圖的橫軸為毫米；人次單位為人次。

### 7.6 統計結果測試
1. 切換景點或年份，確認總人次、平均每月人次、最高單月總人次及有效月份數同步更新。
2. 確認畫面有顯示平均氣溫及降雨量的 Pearson 相關係數。
3. 確認降雨量缺值沒有被當成 0，且畫面提醒相關不代表因果。

### 7.7 輸出檔案測試
執行後確認以下檔案存在：
- `data/final_data.csv`
- `charts/visitors_by_attraction.png`
- `charts/monthly_visitor_trend.png`
- `charts/temperature_vs_visitors.png`
- `charts/rainfall_vs_visitors.png`

### 7.8 錯誤處理測試
1. 先關閉程式。
2. 將 `data/weather.csv` 暫時改名為 `weather_test.csv`。
3. 執行 `python main.py`。
4. 預期系統顯示「資料載入失敗」訊息，指出找不到天氣資料檔。
5. 測試完成後，務必將檔名改回 `weather.csv`。

## 八、資料處理注意事項
- 觀光資料 180 筆；天氣資料 36 筆；正常整合後為 180 筆。
- 原始天氣資料有 5 個月份缺少降雨量；每月對應 5 個景點，因此整合資料有 25 筆降雨量缺失值。
- 缺失值（NaN）不等於 0，程式保留缺失值，計算降雨量相關係數及繪製降雨散佈圖時才排除無效配對。
- Pearson 相關係數僅描述資料的線性關聯，不代表天氣是人潮變化的唯一原因。
- 若要重新讀取 CSV，請關閉視窗後重新執行 `python main.py`；介面上的「重新整理」只更新目前已載入資料的圖表與統計。
