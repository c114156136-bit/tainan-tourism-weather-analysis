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

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# 中文字體設定
plt.rcParams["font.sans-serif"] = [
    "Microsoft JhengHei",
    "Noto Sans CJK TC",
    "SimHei"
]
plt.rcParams["axes.unicode_minus"] = False


def create_charts(data, results, output_dir):
    """
    製作觀光資料視覺化圖表

    data：整合後的資料
    results：C 提供的統計分析結果
    output_dir：圖表輸出資料夾
    """

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    chart_paths = []

    # ========================================
    # 1. 景點總人次長條圖
    # ========================================

    attraction = results.get("attraction_totals")

    if attraction is not None and not attraction.empty:

        fig, ax = plt.subplots(figsize=(10, 6))

        ax.bar(
            attraction["attraction"],
            attraction["visitors"]
        )

        ax.set_title("臺南市各觀光景點總遊客人次")
        ax.set_xlabel("觀光景點")
        ax.set_ylabel("遊客人次（人次）")

        plt.xticks(rotation=30)
        plt.tight_layout()

        path = output_dir / "visitors_by_attraction.png"
        fig.savefig(path, dpi=300)
        plt.close(fig)

        chart_paths.append(path)

    # ========================================
    # 2. 年月人次折線圖
    # ========================================

    monthly = results.get("monthly_totals")

    if monthly is not None and not monthly.empty:

        monthly = monthly.sort_values(
            ["year", "month"]
        ).copy()

        monthly["年月"] = (
            monthly["year"].astype(str)
            + "-"
            + monthly["month"].astype(str).str.zfill(2)
        )

        fig, ax = plt.subplots(figsize=(12, 6))

        ax.plot(
            monthly["年月"],
            monthly["visitors"],
            marker="o"
        )

        ax.set_title("臺南市每月觀光人次變化")
        ax.set_xlabel("年月")
        ax.set_ylabel("遊客人次（人次）")

        plt.xticks(rotation=45)
        plt.tight_layout()

        path = output_dir / "monthly_visitor_trend.png"
        fig.savefig(path, dpi=300)
        plt.close(fig)

        chart_paths.append(path)

    # ========================================
    # 3. 降雨量與遊客人次散佈圖
    # ========================================

    required = ["rainfall_mm", "visitors"]

    if all(col in data.columns for col in required):

        scatter_data = data[required].dropna()

        if not scatter_data.empty:

            fig, ax = plt.subplots(figsize=(8, 6))

            ax.scatter(
                scatter_data["rainfall_mm"],
                scatter_data["visitors"],
                alpha=0.7
            )

            ax.set_title("降雨量與觀光人次關係")
            ax.set_xlabel("每月降雨量（毫米）")
            ax.set_ylabel("遊客人次（人次）")

            plt.tight_layout()

            path = output_dir / "rainfall_vs_visitors.png"
            fig.savefig(path, dpi=300)
            plt.close(fig)

            chart_paths.append(path)

    print(f"成功產生 {len(chart_paths)} 張圖表")

    return chart_paths
      
