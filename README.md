# 臺南市觀光景點人潮與天氣關聯分析

以 Python 整理臺南市觀光景點月遊客人數與每月天氣資料，整合後進行統計分析及視覺化。

## 專案結構

```text
.
├── main.py                 # 執行資料清理、分析及圖表輸出
├── tourism_data.py         # 讀取觀光 CSV
├── weather_data.py         # 讀取天氣 CSV
├── clean_data.py           # 清理及依年月整合資料
├── analysis.py             # 統計摘要及相關係數
├── visualization.py        # 長條圖、折線圖及散佈圖
├── requirements.txt
└── data/
    ├── tourism.csv         # 觀光資料來源表格
    ├── weather.csv         # 天氣資料來源表格
    └── final_data.csv      # 程式產生的整合資料
```

## 安裝與執行

```bash
python -m pip install -r requirements.txt
python main.py
```

請先將取得的資料填入 `data/tourism.csv` 及 `data/weather.csv`。目前提供的是資料欄位範本，尚未內含實際觀光或氣象觀測值；請記錄各筆資料的官方來源，並確認資料期間與景點定義一致。

- `tourism.csv` 欄位：`attraction_name,year,month,visitors`
- `weather.csv` 欄位：`year,month,average_temperature_c,rainfall_mm`

年份及月份應使用西元年和 1–12 月，數值欄位需為有效數字。觀光資料以景點、年份、月份為唯一鍵；天氣資料以年份、月份為唯一鍵。缺少天氣配對的觀光紀錄會保留，天氣欄位留空。

執行後會更新 `data/final_data.csv`，並在 `charts/` 輸出三張圖。資料蒐集模組目前負責讀取整理好的 CSV；不同政府資料來源的下載/API 格式尚需依實際來源另行接入。
