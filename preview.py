"""C 的本機 PyQt6 測試介面；不是正式 main.py，勿當作第五個繳交程式。"""
import sys
from pathlib import Path
from PyQt6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,
    QLabel,QComboBox,QPushButton,QTableWidget,QTableWidgetItem,QFileDialog,QMessageBox,QTabWidget,QHeaderView)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure
import matplotlib
import pandas as pd
from analysis import ROOT, load_data, run_all_analysis, correlation_matrix, export_results
matplotlib.rcParams['font.sans-serif'] = ['Microsoft JhengHei','Noto Sans CJK TC','PingFang TC','DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

class Preview(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('C 組員｜臺南觀光統計測試')
        self.resize(1080,720)
        self.df = load_data(ROOT/'data'/'demo_data.csv')
        self.source = '模擬資料（非實際研究結果）'
        w = QWidget(); self.setCentralWidget(w); layout = QVBoxLayout(w)
        self.status = QLabel(self.source); layout.addWidget(self.status)
        controls = QHBoxLayout(); layout.addLayout(controls)
        self.year = QComboBox(); self.site = QComboBox(); self.chart = QComboBox()
        self.chart.addItems(['景點總人次','月份趨勢','年度總人次','氣溫散點圖','雨量散點圖','相關係數熱力圖'])
        for label, widget in [('年份',self.year),('景點',self.site),('圖表',self.chart)]:
            controls.addWidget(QLabel(label)); controls.addWidget(widget)
        load = QPushButton('載入 CSV'); load.clicked.connect(self.open_csv); controls.addWidget(load)
        save = QPushButton('匯出篩選結果'); save.clicked.connect(self.save_results); controls.addWidget(save)
        self.tabs = QTabWidget(); layout.addWidget(self.tabs)
        chartpage = QWidget(); chartlayout = QVBoxLayout(chartpage)
        self.figure = Figure(figsize=(8,4), layout='constrained'); self.canvas = FigureCanvasQTAgg(self.figure)
        chartlayout.addWidget(NavigationToolbar2QT(self.canvas,self)); chartlayout.addWidget(self.canvas)
        self.tabs.addTab(chartpage,'圖表')
        tablepage = QWidget(); tablelayout = QVBoxLayout(tablepage)
        self.table_select = QComboBox(); self.table = QTableWidget(); tablelayout.addWidget(self.table_select); tablelayout.addWidget(self.table)
        self.tabs.addTab(tablepage,'統計結果')
        self.reset_filters()
        for c in [self.year,self.site,self.chart]: c.currentIndexChanged.connect(self.refresh)
        self.table_select.currentIndexChanged.connect(self.show_table)
        self.refresh()

    def reset_filters(self):
        for box, values in [(self.year, sorted(self.df.year.unique())),(self.site, sorted(self.df.attraction.unique()))]:
            box.blockSignals(True); box.clear(); box.addItem('全部',None)
            for val in values: box.addItem(str(val),str(val))
            box.blockSignals(False)

    def open_csv(self):
        path,_ = QFileDialog.getOpenFileName(self,'開啟 B 的 CSV',str(ROOT/'data'),'CSV (*.csv)')
        if not path: return
        try:
            df = load_data(path)
            if df.empty: raise ValueError('資料為空')
            self.df = df; self.source = ('模擬資料（非實際研究結果）：' if Path(path).name == 'demo_data.csv' else '已載入 CSV（請確認是否為正式資料）：')+path
            self.status.setText(self.source); self.reset_filters(); self.refresh()
        except Exception as e: QMessageBox.warning(self,'讀取失敗',str(e))

    def refresh(self):
        df = self.df.copy()
        if self.year.currentData() is not None: df = df[df.year == int(self.year.currentData())]
        if self.site.currentData() is not None: df = df[df.attraction == self.site.currentData()]
        self.results = run_all_analysis(df)
        old = self.table_select.currentText(); self.table_select.blockSignals(True)
        self.table_select.clear(); self.table_select.addItems(list(self.results))
        if old in self.results: self.table_select.setCurrentText(old)
        self.table_select.blockSignals(False); self.show_table()
        self.figure.clear(); ax = self.figure.add_subplot(111); chart = self.chart.currentText()
        if df.empty: ax.text(.5,.5,'查無資料',ha='center',transform=ax.transAxes)
        elif chart == '景點總人次':
            s = self.results['attraction_summary']; ax.bar(s.attraction,s.total_visitors); ax.set_ylabel('遊客人次'); ax.tick_params(axis='x',labelrotation=20)
        elif chart == '月份趨勢':
            for site,g in df.groupby('attraction'):
                dates = pd.to_datetime(dict(year=g.year,month=g.month,day=1)); ax.plot(dates,g.visitors,marker='o',label=site)
            ax.legend(fontsize=8); ax.set_ylabel('遊客人次'); self.figure.autofmt_xdate()
        elif chart == '年度總人次':
            s = self.results['yearly_summary']; p = s.pivot(index='year',columns='attraction',values='total_visitors'); p.plot.bar(ax=ax); ax.set_ylabel('已取得月份人次合計')
        elif chart in ['氣溫散點圖','雨量散點圖']:
            factor = 'temperature' if chart == '氣溫散點圖' else 'rainfall'
            for site,g in df.groupby('attraction'): ax.scatter(g[factor],g.visitors,label=site,alpha=.7)
            ax.set_xlabel('平均氣溫 (°C)' if factor=='temperature' else '降雨量 (mm)'); ax.set_ylabel('遊客人次'); ax.legend(fontsize=8)
        elif self.site.currentData() is None:
            ax.text(.5,.5,'請先選擇單一景點',ha='center',transform=ax.transAxes)
        else:
            m = correlation_matrix(df,self.site.currentData()); im = ax.imshow(m,vmin=-1,vmax=1,cmap='coolwarm')
            labels = ['氣溫','雨量','人次']; ax.set_xticks(range(3),labels); ax.set_yticks(range(3),labels)
            for i in range(3):
                for j in range(3):
                    v=m.iloc[i,j]; ax.text(j,i,'NA' if pd.isna(v) else f'{v:.2f}',ha='center',va='center')
            self.figure.colorbar(im,ax=ax)
        ax.set_title(chart + ('（模擬）' if self.source.startswith('模擬') else '')); self.canvas.draw_idle()

    def show_table(self):
        name = self.table_select.currentText()
        if not name: return
        df = self.results[name]; self.table.setRowCount(len(df)); self.table.setColumnCount(len(df.columns)); self.table.setHorizontalHeaderLabels(list(df.columns))
        for i,row in enumerate(df.itertuples(index=False,name=None)):
            for j,v in enumerate(row): self.table.setItem(i,j,QTableWidgetItem('NA' if pd.isna(v) else f'{v:.3f}' if isinstance(v,float) else str(v)))
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)

    def save_results(self):
        path = QFileDialog.getExistingDirectory(self,'選擇匯出資料夾')
        if path:
            try: export_results(self.results,path); QMessageBox.information(self,'完成','已匯出統計 CSV；請保留資料來源標示。')
            except Exception as e: QMessageBox.warning(self,'匯出失敗',str(e))

if __name__ == '__main__':
    app=QApplication(sys.argv); window=Preview(); window.show(); sys.exit(app.exec())
