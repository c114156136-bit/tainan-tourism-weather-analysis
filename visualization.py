"""D：資料視覺化。依 C 的統計結果及 B 的整合資料輸出 PNG 圖表。"""
from pathlib import Path
import warnings

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager


def _configure_chinese_font():
    """依執行環境選擇可用中文字型；Windows 通常會使用微軟正黑體。"""
    candidates = [
        "Microsoft JhengHei", "Microsoft YaHei", "Noto Sans CJK TC",
        "Noto Sans CJK SC", "PingFang TC", "SimHei", "Arial Unicode MS"
    ]
    available = {font.name for font in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name, "DejaVu Sans"]
            break
    else:
        plt.rcParams["font.sans-serif"] = candidates + ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False


_configure_chinese_font()


def _numeric(frame, columns):
    missing = [col for col in columns if col not in frame.columns]
    if missing:
        raise ValueError(f"圖表資料缺少必要欄位：{missing}")
    result = frame.copy()
    for col in columns:
        result[col] = pd.to_numeric(result[col], errors="coerce")
    return result


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def create_charts(data, results, output_dir) -> list[Path]:
    """輸出景點比較、年月趨勢、氣溫散佈及降雨散佈四張圖。"""
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data 必須是 pandas.DataFrame")
    if not isinstance(results, dict):
        raise TypeError("results 必須是 analyze_data() 回傳的字典")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []

    # 1. 五個景點總人次比較（單位：百萬人次）
    totals = results.get("attraction_totals")
    if isinstance(totals, pd.DataFrame) and not totals.empty:
        totals = _numeric(totals, ["total_visitors"]).dropna(subset=["total_visitors"])
        if "attraction_name" not in totals.columns:
            raise ValueError("attraction_totals 缺少 attraction_name 欄位")
        if not totals.empty:
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.bar(totals["attraction_name"].astype(str), totals["total_visitors"] / 1_000_000)
            ax.set_title("臺南市各觀光景點總遊客人次")
            ax.set_xlabel("觀光景點")
            ax.set_ylabel("遊客人次（百萬人）")
            ax.tick_params(axis="x", rotation=25)
            path = output_dir / "visitors_by_attraction.png"
            _save(fig, path)
            paths.append(path)
    else:
        warnings.warn("景點總人次資料為空，略過長條圖。", RuntimeWarning)

    # 2. 36 個年月的總人次趨勢
    monthly = results.get("monthly_totals")
    if isinstance(monthly, pd.DataFrame) and not monthly.empty:
        monthly = _numeric(monthly, ["year", "month", "total_visitors"])
        monthly = monthly.dropna(subset=["year", "month", "total_visitors"])
        if not monthly.empty:
            monthly = monthly.sort_values(["year", "month"]).copy()
            labels = monthly.apply(lambda r: f"{int(r.year)}-{int(r.month):02d}", axis=1)
            fig, ax = plt.subplots(figsize=(12, 6))
            x = list(range(len(monthly)))
            ax.plot(x, monthly["total_visitors"], marker="o", linewidth=1.5, markersize=4)
            positions = x[::3]
            ax.set_xticks(positions)
            ax.set_xticklabels(labels.iloc[::3], rotation=45, ha="right")
            ax.set_title("臺南市年月觀光人次變化")
            ax.set_xlabel("年月")
            ax.set_ylabel("遊客人次（人次）")
            path = output_dir / "monthly_visitor_trend.png"
            _save(fig, path)
            paths.append(path)

    # 3. 平均氣溫與遊客人次散佈圖
    temp = _numeric(data, ["average_temperature_c", "visitors"]).dropna(
        subset=["average_temperature_c", "visitors"]
    )
    if not temp.empty:
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(temp["average_temperature_c"], temp["visitors"], alpha=0.65)
        ax.set_title("平均氣溫與觀光人次關係（相關不代表因果）")
        ax.set_xlabel("每月平均氣溫（°C）")
        ax.set_ylabel("遊客人次（人次）")
        path = output_dir / "temperature_vs_visitors.png"
        _save(fig, path)
        paths.append(path)
    else:
        warnings.warn("沒有足夠的有效氣溫資料，略過氣溫散佈圖。", RuntimeWarning)

    # 4. 降雨量與遊客人次散佈圖；NaN 保持缺失，不補成 0
    rain = _numeric(data, ["rainfall_mm", "visitors"]).dropna(
        subset=["rainfall_mm", "visitors"]
    )
    if not rain.empty:
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(rain["rainfall_mm"], rain["visitors"], alpha=0.65)
        ax.set_title("降雨量與觀光人次關係（相關不代表因果）")
        ax.set_xlabel("每月降雨量（毫米）")
        ax.set_ylabel("遊客人次（人次）")
        path = output_dir / "rainfall_vs_visitors.png"
        _save(fig, path)
        paths.append(path)
    else:
        warnings.warn("沒有足夠的有效降雨資料，略過降雨散佈圖。", RuntimeWarning)

    print(f"資料視覺化完成：成功產生 {len(paths)} 張圖表。")
    for path in paths:
        print(f"  - {path}")
    return paths
