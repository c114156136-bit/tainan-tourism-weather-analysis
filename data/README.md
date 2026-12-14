# data/ 資料夾規格

- A 負責來源資料及 `tourism.csv`、`weather.csv` 欄位整理。
- B 負責檢查及產生 `final_data.csv`。
- 目前 CSV 僅包含欄位名稱，沒有範例或實際觀測資料。
- 欄位名稱、順序、編碼、單位及年月格式依專案根目錄 `README.md` 的共同規格；未經全組同意不可自行修改。
- `tourism.csv` 唯一鍵：`attraction_name + year + month`。
- `weather.csv` 唯一鍵：`year + month`。
- `final_data.csv` 是整合資料欄位範本；有程式產出時，其欄位順序為 `attraction_name,year,month,visitors,average_temperature_c,rainfall_mm`。
