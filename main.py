# 臺南市觀光景點人潮與天氣關聯分析主程式
# ========================================
# D：主程式及整合（main.py）
# 本檔目前僅為小組規格備註，尚未實作。
# ========================================

# 一、負責功能
# 1. 串接 A 的觀光及天氣資料讀取介面。
# 2. 呼叫 B 的 clean_and_merge() 整理並整合資料。
# 3. 將整合資料輸出至 data/final_data.csv，欄位順序依共同規格。
# 4. 呼叫 C 的 analyze_data() 取得統計結果。
# 5. 呼叫 D 的 create_charts() 輸出圖表。
# 6. 確認輸入檔案及必要欄位存在；錯誤需清楚顯示，不可假裝成功。

# 二、預定執行流程
# 1. 從 data/tourism.csv 讀取觀光資料。
# 2. 從 data/weather.csv 讀取天氣資料。
# 3. 清理及依 year、month 左連接資料。
# 4. 輸出 data/final_data.csv。
# 5. 執行統計分析並產生圖表。
# 6. 圖表輸出至 charts/。

# 三、統一匯入介面
# tourism_data.load_tourism_data(path) -> pandas.DataFrame
# weather_data.load_weather_data(path) -> pandas.DataFrame
# clean_data.clean_and_merge(tourism, weather) -> pandas.DataFrame
# analysis.analyze_data(data) -> dict[str, pandas.DataFrame]
# visualization.create_charts(data, results, output_dir) -> list[pathlib.Path]
# 不在本檔重新實作其他組員負責的邏輯。


# ========================================
# 臺南市觀光景點人潮與天氣關聯分析
# D：主程式（main.py）
# ========================================


from pathlib import Path
import sys

import pandas as pd
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QMainWindow, QMessageBox, QPushButton, QVBoxLayout, QWidget
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

import tourism_data
import weather_data
import clean_data
import analysis
import visualization

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHART_DIR = BASE_DIR / "charts"
TOURISM_FILE = DATA_DIR / "tourism.csv"
WEATHER_FILE = DATA_DIR / "weather.csv"
FINAL_FILE = DATA_DIR / "final_data.csv"


def load_project_data():
    """依序整合 A、B、C、D，回傳整合資料與統計結果。"""
    for path in (TOURISM_FILE, WEATHER_FILE):
        if not path.is_file():
            raise FileNotFoundError(f"找不到必要資料檔：{path}")

    tourism = tourism_data.load_tourism_data(TOURISM_FILE)
    weather = weather_data.load_weather_data(WEATHER_FILE)
    final_data = clean_data.clean_and_merge(tourism, weather)

    expected = ["attraction_name", "year", "month", "visitors",
                "average_temperature_c", "rainfall_mm"]
    if list(final_data.columns) != expected:
        raise ValueError(f"B 回傳欄位不符合規格：{list(final_data.columns)}")
    if final_data.empty:
        raise ValueError("整合後沒有資料，請確認 A、B 的資料")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    final_data.to_csv(FINAL_FILE, index=False, encoding="utf-8-sig")
    results = analysis.analyze_data(final_data)
    required = {"attraction_totals", "monthly_totals", "yearly_totals", "weather_correlations"}
    if not isinstance(results, dict) or not required.issubset(results):
        raise ValueError("C 的 analyze_data() 回傳格式不符合共同規格")

    visualization.create_charts(final_data, results, CHART_DIR)
    return final_data, results


class ChartCanvas(FigureCanvas):
    def __init__(self, parent=None):
        self.figure = Figure(figsize=(8, 5), dpi=100, tight_layout=True)
        self.axes = self.figure.add_subplot(111)
        super().__init__(self.figure)
        self.setParent(parent)


class MainWindow(QMainWindow):
    """PyQt6 主視窗：景點/年份篩選、圖表切換、統計結果呈現。"""
    def __init__(self, data: pd.DataFrame, results: dict):
        super().__init__()
        self.data = data.copy()
        self.results = results
        self.setWindowTitle("臺南市觀光景點人潮與天氣關聯分析")
        self.resize(1200, 820)
        self._build_ui()
        self._populate_filters()
        self.update_dashboard()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(12)

        title = QLabel("臺南市觀光景點人潮與天氣關聯分析")
        title.setObjectName("mainTitle")
        subtitle = QLabel("2023–2025 年觀光人次、平均氣溫及降雨量資料分析")
        subtitle.setObjectName("subtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        filter_panel = QFrame()
        filter_panel.setObjectName("panel")
        filters = QHBoxLayout(filter_panel)
        filters.addWidget(QLabel("觀光景點"))
        self.attraction_combo = QComboBox()
        self.attraction_combo.currentIndexChanged.connect(self.update_dashboard)
        filters.addWidget(self.attraction_combo, 2)
        filters.addWidget(QLabel("年份"))
        self.year_combo = QComboBox()
        self.year_combo.currentIndexChanged.connect(self.update_dashboard)
        filters.addWidget(self.year_combo, 1)
        filters.addWidget(QLabel("圖表類型"))
        self.chart_combo = QComboBox()
        self.chart_combo.addItems([
            "景點總人次長條圖", "年月人次折線圖", "年度人次比較圖",
            "平均氣溫與人次散佈圖", "降雨量與人次散佈圖"
        ])
        self.chart_combo.currentIndexChanged.connect(self.update_dashboard)
        filters.addWidget(self.chart_combo, 2)
        refresh = QPushButton("重新整理")
        refresh.clicked.connect(self.update_dashboard)
        filters.addWidget(refresh)
        root.addWidget(filter_panel)

        stats = QGridLayout()
        self.total_value = self._make_stat_card(stats, 0, "篩選後總人次")
        self.average_value = self._make_stat_card(stats, 1, "平均每月人次")
        self.peak_value = self._make_stat_card(stats, 2, "最高單月總人次")
        self.records_value = self._make_stat_card(stats, 3, "有效月份數")
        root.addLayout(stats)

        chart_panel = QFrame()
        chart_panel.setObjectName("panel")
        chart_layout = QVBoxLayout(chart_panel)
        self.chart_title = QLabel("資料視覺化")
        self.chart_title.setObjectName("sectionTitle")
        chart_layout.addWidget(self.chart_title)
        self.canvas = ChartCanvas(self)
        chart_layout.addWidget(self.canvas, 1)
        root.addWidget(chart_panel, 1)

        result_panel = QFrame()
        result_panel.setObjectName("panel")
        result_layout = QVBoxLayout(result_panel)
        result_heading = QLabel("統計分析結果")
        result_heading.setObjectName("sectionTitle")
        result_layout.addWidget(result_heading)
        self.correlation_label = QLabel("天氣相關係數：")
        self.correlation_label.setWordWrap(True)
        self.correlation_label.setObjectName("resultText")
        result_layout.addWidget(self.correlation_label)
        self.data_note = QLabel(
            "資料說明：觀光資料 180 筆、天氣資料 36 筆；降雨量缺失值保留，不以 0 代替。"
        )
        self.data_note.setWordWrap(True)
        self.data_note.setObjectName("note")
        result_layout.addWidget(self.data_note)
        self.causation_note = QLabel("注意：相關係數僅表示資料間的線性關聯，不代表因果關係。")
        self.causation_note.setObjectName("note")
        result_layout.addWidget(self.causation_note)
        root.addWidget(result_panel)

        self.statusBar().showMessage(f"資料載入完成｜共 {len(self.data)} 筆觀光資料")
        self.setStyleSheet("""
            QMainWindow { background: #f4f6f9; }
            QLabel#mainTitle { font-size: 23px; font-weight: 700; color: #20334a; }
            QLabel#subtitle { color: #65758b; font-size: 12px; }
            QFrame#panel { background: white; border: 1px solid #e1e6ed; border-radius: 10px; }
            QLabel#sectionTitle { font-size: 16px; font-weight: 650; color: #26384d; }
            QLabel#statTitle { color: #66758a; font-size: 12px; }
            QLabel#statValue { color: #176b87; font-size: 20px; font-weight: 700; }
            QLabel#resultText { color: #34465c; font-size: 13px; }
            QLabel#note { color: #7b8795; font-size: 11px; }
            QComboBox {
                        padding: 7px 9px;
                        border: 1px solid #d5dce5;
                        border-radius: 6px;
                        background-color: white;
                        color: #26384d;
                        min-height: 25px;
                    }

            QComboBox QAbstractItemView {
                        background-color: white;
                        color: #26384d;
                        selection-background-color: #dceef5;
                        selection-color: #20334a;
                        border: 1px solid #d5dce5;
                        outline: none;
                    }

            QPushButton {
                        padding: 7px 9px;
                        border: 1px solid #d5dce5;
                        border-radius: 6px;
                        background: #176b87;
                        color: white;
                        font-weight: 600;
                    }
            QPushButton { background: #176b87; color: white; font-weight: 600; }
            QPushButton:hover { background: #12566d; }
        """)

    def _make_stat_card(self, grid, column, label):
        card = QFrame()
        card.setObjectName("panel")
        layout = QVBoxLayout(card)
        heading = QLabel(label)
        heading.setObjectName("statTitle")
        value = QLabel("—")
        value.setObjectName("statValue")
        layout.addWidget(heading)
        layout.addWidget(value)
        grid.addWidget(card, 0, column)
        return value

    def _populate_filters(self):
        self.attraction_combo.blockSignals(True)
        self.attraction_combo.addItem("全部景點", "__ALL__")
        for name in sorted(self.data["attraction_name"].dropna().unique().tolist()):
            self.attraction_combo.addItem(str(name), str(name))
        self.attraction_combo.blockSignals(False)

        self.year_combo.blockSignals(True)
        self.year_combo.addItem("全部年份", "__ALL__")
        for year in sorted(self.data["year"].dropna().unique().tolist()):
            self.year_combo.addItem(str(int(year)), int(year))
        self.year_combo.blockSignals(False)

    def filtered_data(self):
        frame = self.data.copy()
        attraction = self.attraction_combo.currentData()
        year = self.year_combo.currentData()
        if attraction != "__ALL__":
            frame = frame[frame["attraction_name"] == attraction]
        if year != "__ALL__":
            frame = frame[frame["year"] == int(year)]
        return frame

    @staticmethod
    def _fmt(value):
        return "—" if pd.isna(value) else f"{value:,.0f}"

    def update_dashboard(self, *_):
        frame = self.filtered_data()
        valid = pd.to_numeric(frame["visitors"], errors="coerce").dropna()
        monthly = (frame.groupby(["year", "month"])["visitors"]
                   .sum(min_count=1).dropna())
        total = valid.sum() if not valid.empty else float("nan")
        average_month = monthly.mean() if not monthly.empty else float("nan")
        peak_month = monthly.max() if not monthly.empty else float("nan")
        self.total_value.setText(self._fmt(total) + " 人次" if pd.notna(total) else "—")
        self.average_value.setText(self._fmt(average_month) + " 人次" if pd.notna(average_month) else "—")
        self.peak_value.setText(self._fmt(peak_month) + " 人次" if pd.notna(peak_month) else "—")
        self.records_value.setText(f"{len(monthly)} 個月")
        self._draw_chart(frame)
        self._update_correlations(frame)
        self.statusBar().showMessage(f"目前顯示 {len(frame)} 筆資料")

    def _draw_chart(self, frame):
        ax = self.canvas.axes
        ax.clear()
        choice = self.chart_combo.currentText()
        self.chart_title.setText(
            f"{choice}｜{self.attraction_combo.currentText()}｜{self.year_combo.currentText()}"
        )

        if frame.empty:
            ax.text(0.5, 0.5, "目前篩選條件沒有資料", ha="center", va="center", transform=ax.transAxes)
        elif choice == "景點總人次長條圖":
            grouped = (
                frame.groupby("attraction_name")["visitors"]
                .sum(min_count=1)
                .dropna()
                .sort_values(ascending=False)
            )

            if not grouped.empty:
                x = range(len(grouped))

                ax.bar(
                    x,
                    grouped.values / 1_000_000,
                    width=0.45
                )

                ax.set_xticks(list(x))
                ax.set_xticklabels(
                    grouped.index.astype(str),
                    rotation=25,
                    ha="right"
                )

                # 保留左右空間，避免單一長條圖滿版
                ax.set_xlim(-0.7, len(grouped) - 0.3)

                # 柱子上方保留空間
                max_value = (grouped.max() / 1_000_000)
                ax.set_ylim(0, max_value * 1.15 if max_value > 0 else 1)

            ax.set_xlabel("觀光景點")
            ax.set_ylabel("遊客人次（百萬人）")
        elif choice == "年月人次折線圖":
            grouped = (frame.groupby(["year", "month"])["visitors"]
                       .sum(min_count=1).dropna().reset_index().sort_values(["year", "month"]))
            if not grouped.empty:
                labels = grouped.apply(lambda r: f"{int(r.year)}-{int(r.month):02d}", axis=1)
                x = list(range(len(grouped)))
                ax.plot(x, grouped["visitors"], marker="o", linewidth=1.6)
                positions = x[::max(1, len(x) // 12)]
                ax.set_xticks(positions)
                ax.set_xticklabels(labels.iloc[::max(1, len(x) // 12)], rotation=40, ha="right")
            ax.set_xlabel("年月")
            ax.set_ylabel("遊客人次（人次）")
        elif choice == "年度人次比較圖":
            grouped = frame.groupby("year")["visitors"].sum(min_count=1).dropna().sort_index()
            ax.bar(grouped.index.astype(int).astype(str), grouped.values / 1_000_000)
            ax.set_xlabel("年份")
            ax.set_ylabel("遊客人次（百萬人）")
        elif choice == "平均氣溫與人次散佈圖":
            scatter = frame[["average_temperature_c", "visitors"]].apply(pd.to_numeric, errors="coerce").dropna()
            if scatter.empty:
                ax.text(0.5, 0.5, "沒有足夠的有效氣溫資料", ha="center", va="center", transform=ax.transAxes)
            else:
                ax.scatter(scatter["average_temperature_c"], scatter["visitors"], alpha=0.7)
            ax.set_xlabel("每月平均氣溫（°C）")
            ax.set_ylabel("遊客人次（人次）")
        else:
            scatter = frame[["rainfall_mm", "visitors"]].apply(pd.to_numeric, errors="coerce").dropna()
            if scatter.empty:
                ax.text(0.5, 0.5, "沒有足夠的有效降雨資料", ha="center", va="center", transform=ax.transAxes)
            else:
                ax.scatter(scatter["rainfall_mm"], scatter["visitors"], alpha=0.7)
            ax.set_xlabel("每月降雨量（毫米）")
            ax.set_ylabel("遊客人次（人次）")

        ax.set_title(choice)
        ax.grid(axis="y", alpha=0.2)
        self.canvas.figure.tight_layout()
        self.canvas.draw_idle()

    def _update_correlations(self, frame):
        if frame.empty:
            self.correlation_label.setText("目前篩選條件沒有資料，無法計算相關係數。")
            return
        filtered_results = analysis.analyze_data(frame)
        corr = filtered_results["weather_correlations"]
        labels = {"average_temperature_c": "平均氣溫", "rainfall_mm": "降雨量"}
        parts = []
        for _, row in corr.iterrows():
            value = row["pearson_r"]
            label = labels.get(row["weather_factor"], str(row["weather_factor"]))
            parts.append(
                f"{label}：Pearson r = {value:.3f}" if pd.notna(value)
                else f"{label}：有效資料不足，無法計算"
            )
        self.correlation_label.setText("　｜　".join(parts))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("臺南市觀光分析")
    try:
        data, results = load_project_data()
    except Exception as exc:
        QMessageBox.critical(
            None, "資料載入失敗",
            f"無法啟動分析系統：\n{type(exc).__name__}: {exc}\n\n請確認 data 資料夾、A/B/C 模組及 CSV 欄位。"
        )
        return 1
    window = MainWindow(data, results)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
