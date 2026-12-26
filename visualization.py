# 臺南市觀光景點人潮與天氣關聯分析－資料視覺化
# ========================================
# D：資料視覺化（visualization.py）
# 本檔目前僅為小組規格備註，尚未實作。
# ========================================

# 一、負責功能
# 1. 使用 Matplotlib 將 C 提供的統計結果及整合資料製作圖表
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

# ========================================
# 臺南市觀光景點人潮與天氣關聯分析
# D：資料視覺化（visualization.py）
# ========================================


from pathlib import Path
import warnings

import pandas as pd
import matplotlib.pyplot as plt


# 優先使用 Windows 常見中文字體；若環境沒有，Matplotlib 會依序尋找可用字體。
plt.rcParams["font.sans-serif"] = [
    "Microsoft JhengHei",
    "Noto Sans CJK TC",
    "Noto Sans CJK SC",
    "SimHei",
    "DejaVu Sans",
]
plt.rcParams["axes.unicode_minus"] = False


def _numeric_columns(frame, columns):
    """確認欄位存在，並將指定欄位轉為數值；不修改傳入的原始資料。"""
    missing = [column for column in columns if column not in frame.columns]
    if missing:
        raise ValueError(f"圖表資料缺少必要欄位：{missing}")

    result = frame.copy()
    for column in columns:
        result[column] = pd.to_numeric(result[column], errors="coerce")
    return result


def _save_figure(fig, path):
    """統一儲存圖表並關閉畫布，避免連續執行時累積資源。"""
    fig.tight_layout()
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def create_charts(data, results, output_dir) -> list[Path]:
    """
    依照小組 README 與 C 組 analysis.py 的實際回傳格式製作圖表。

    data：B 的 clean_and_merge() 回傳資料。
    results：C 的 analyze_data(data) 回傳字典。
    output_dir：圖表輸出資料夾。
    回傳：成功產生的 PNG 圖檔路徑。
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data 必須是 pandas.DataFrame")
    if not isinstance(results, dict):
        raise TypeError("results 必須是 analyze_data() 回傳的字典")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    chart_paths = []

    # 1. 景點總人次長條圖
    # C 的實際欄位：attraction_name、total_visitors。
    attraction = results.get("attraction_totals")
    if isinstance(attraction, pd.DataFrame) and not attraction.empty:
        attraction = _numeric_columns(
            attraction, ["total_visitors"]
        ).dropna(subset=["total_visitors"])

        if "attraction_name" not in attraction.columns:
            raise ValueError("attraction_totals 缺少 attraction_name 欄位")

        if not attraction.empty:
            fig, ax = plt.subplots(figsize=(10, 6))
            # 將人次換算成百萬人，避免座標軸出現 1e6 科學記號。
            visitors_million = attraction["total_visitors"] / 1_000_000
            ax.bar(attraction["attraction_name"].astype(str),
                   visitors_million)
            ax.set_title("臺南市各觀光景點總遊客人次")
            ax.set_xlabel("觀光景點")
            ax.set_ylabel("遊客人次（百萬人）")
            ax.tick_params(axis="x", labelrotation=25)
            _save_figure(fig, output_dir / "visitors_by_attraction.png")
            chart_paths.append(output_dir / "visitors_by_attraction.png")
    else:
        warnings.warn("景點總人次資料為空，略過長條圖。", RuntimeWarning)

    # 2. 年月人次折線圖
    # C 的實際欄位：year、month、total_visitors。
    monthly = results.get("monthly_totals")
    if isinstance(monthly, pd.DataFrame) and not monthly.empty:
        monthly = _numeric_columns(
            monthly, ["year", "month", "total_visitors"]
        ).dropna(subset=["year", "month", "total_visitors"])

        if not monthly.empty:
            monthly = monthly.sort_values(["year", "month"]).copy()
            monthly["年月"] = (
                monthly["year"].astype(int).astype(str)
                + "-"
                + monthly["month"].astype(int).astype(str).str.zfill(2)
            )

            fig, ax = plt.subplots(figsize=(12, 6))
            x_values = range(len(monthly))
            ax.plot(x_values, monthly["total_visitors"], marker="o",
                    linewidth=1.5, markersize=4)
            # 每三個月顯示一個刻度，避免 36 個月份標籤擠在一起。
            tick_positions = list(x_values)[::3]
            tick_labels = monthly["年月"].iloc[::3].tolist()
            ax.set_xticks(tick_positions)
            ax.set_xticklabels(tick_labels, rotation=45, ha="right")
            ax.set_title("臺南市年月觀光人次變化")
            ax.set_xlabel("年月")
            ax.set_ylabel("遊客人次（人次）")
            _save_figure(fig, output_dir / "monthly_visitor_trend.png")
            chart_paths.append(output_dir / "monthly_visitor_trend.png")
    else:
        warnings.warn("年月人次資料為空，略過折線圖。", RuntimeWarning)

    # 3. 降雨量與遊客人次散佈圖
    # 使用 B 整合資料中的原始共同欄位。缺值不補 0。
    required = ["rainfall_mm", "visitors"]
    if all(column in data.columns for column in required):
        scatter_data = _numeric_columns(data, required).dropna(subset=required)
        if not scatter_data.empty:
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.scatter(scatter_data["rainfall_mm"],
                       scatter_data["visitors"], alpha=0.65)
            ax.set_title("降雨量與觀光人次關係（相關不代表因果）")
            ax.set_xlabel("每月降雨量（毫米）")
            ax.set_ylabel("遊客人次（人次）")
            _save_figure(fig, output_dir / "rainfall_vs_visitors.png")
            chart_paths.append(output_dir / "rainfall_vs_visitors.png")
        else:
            warnings.warn("降雨量與遊客人次沒有足夠的有效配對資料，略過散佈圖。", RuntimeWarning)
    else:
        missing = [column for column in required if column not in data.columns]
        warnings.warn(f"整合資料缺少 {missing}，略過散佈圖。", RuntimeWarning)

    print(f"資料視覺化完成：成功產生 {len(chart_paths)} 張圖表。")
    for path in chart_paths:
        print(f"  - {path}")

    return chart_paths
