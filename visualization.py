from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def create_charts(data, output_dir="charts"):
    """Save attraction comparison, monthly trend, and rainfall scatter charts."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    by_attraction = data.groupby("attraction_name")["visitors"].sum().sort_values()
    ax = by_attraction.plot(kind="barh", figsize=(9, 5), title="Visitor counts by attraction")
    ax.set_xlabel("Visitors")
    ax.set_ylabel("Attraction")
    ax.figure.tight_layout()
    ax.figure.savefig(output_dir / "visitors_by_attraction.png", dpi=150)
    plt.close(ax.figure)

    monthly = data.groupby(["year", "month"], as_index=False)["visitors"].sum()
    monthly["period"] = monthly["year"].astype(str) + "-" + monthly["month"].astype(str).str.zfill(2)
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly["period"], monthly["visitors"], marker="o")
    ax.set(title="Monthly visitor trend", xlabel="Year-month", ylabel="Visitors")
    ax.tick_params(axis="x", labelrotation=60)
    fig.tight_layout()
    fig.savefig(output_dir / "monthly_visitor_trend.png", dpi=150)
    plt.close(fig)

    scatter_data = data.dropna(subset=["rainfall_mm", "visitors"])
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(scatter_data["rainfall_mm"], scatter_data["visitors"], alpha=0.7)
    ax.set(title="Rainfall and visitor counts", xlabel="Rainfall (mm)", ylabel="Visitors")
    fig.tight_layout()
    fig.savefig(output_dir / "rainfall_vs_visitors.png", dpi=150)
    plt.close(fig)
