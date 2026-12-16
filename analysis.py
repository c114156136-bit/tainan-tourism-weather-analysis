"""C 組員：統計分析模組。可獨立測試，也可由 PyQt6 主程式匯入。"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REQUIRED = ['attraction', 'category', 'year', 'month', 'visitors',
            'station_id', 'temperature', 'rainfall']


def validate_data(df):
    """檢查 B 的交付格式，不任意填補缺失值或刪除衝突資料。"""
    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f'缺少欄位：{sorted(missing)}')
    df = df.copy()
    for col in ['attraction', 'category', 'station_id']:
        df[col] = df[col].astype('string').str.strip()
    for col in ['year', 'month', 'visitors', 'temperature', 'rainfall']:
        original = df[col]
        df[col] = pd.to_numeric(original, errors='coerce')
        if (original.notna() & df[col].isna()).any() or np.isinf(df[col].dropna()).any():
            raise ValueError(f'{col} 含非數字或無限值，請 B 檢查')
    if df[['attraction', 'category', 'year', 'month']].isna().any().any() or (df[['attraction','category']] == '').any().any():
        raise ValueError('景點、類型、年份及月份不可缺失')
    if not df['year'].between(2023, 2025).all() or not df['month'].between(1, 12).all():
        raise ValueError('研究期間為 2023–2025 年，月份須為 1–12')
    if any((df[c] % 1 != 0).any() for c in ['year', 'month']):
        raise ValueError('年、月必須為整數')
    for col in ['visitors', 'rainfall']:
        if (df[col].dropna() < 0).any():
            raise ValueError(f'{col} 不可為負數')
    if (df['visitors'].dropna() % 1 != 0).any():
        raise ValueError('遊客人次必須為整數')
    if df.duplicated(['attraction','year','month']).any():
        raise ValueError('同一景點年月重複，請 B 確認')
    if (df.groupby('attraction')['category'].nunique() > 1).any():
        raise ValueError('同一景點的類型不一致')
    df[['year','month']] = df[['year','month']].astype(int)
    return df.sort_values(['attraction','year','month']).reset_index(drop=True)


def load_data(path):
    return validate_data(pd.read_csv(path, dtype={'station_id': str}, encoding='utf-8-sig'))


def calculate_descriptive_statistics(df):
    """Week 5：groupby + agg；標準差採描述性母體定義。"""
    s = df.groupby(['attraction','category'])['visitors'].agg(
        total_visitors=lambda x: x.sum(min_count=1),
        average_visitors='mean', median_visitors='median',
        min_visitors='min', max_visitors='max',
        std_visitors=lambda x: x.std(ddof=0), valid_months='count', rows='size'
    ).reset_index()
    s['cv_pct'] = s['std_visitors'] / s['average_visitors'].replace(0, np.nan) * 100
    return s


def calculate_total_visitors(df):
    return calculate_descriptive_statistics(df)[['attraction','total_visitors','valid_months']]


def calculate_average_visitors(df):
    return calculate_descriptive_statistics(df)[['attraction','average_visitors','valid_months']]


def rank_attractions(df):
    s = calculate_descriptive_statistics(df)
    # 僅在有效年月完全一致時排名，避免以不完整總量比較。
    period_sets = [set(zip(g.year, g.month)) for _, g in df.dropna(subset=['visitors']).groupby('attraction')]
    comparable = bool(period_sets) and len(period_sets) == len(s) and all(p == period_sets[0] for p in period_sets)
    s['rank'] = s['total_visitors'].rank(method='min', ascending=False) if comparable else np.nan
    s['comparable_periods'] = comparable
    return s.sort_values('total_visitors', ascending=False).reset_index(drop=True)


def analyze_monthly_trend(df):
    """保留年月，避免將不同年度的同月混為同一筆。"""
    return df[['attraction','category','year','month','visitors','temperature','rainfall']].copy()


def analyze_monthly_average(df):
    return df.groupby(['attraction','month'])['visitors'].agg(
        average_visitors='mean', valid_years='count').reset_index()


def analyze_yearly_trend(df):
    s = df.groupby(['attraction','year'])['visitors'].agg(
        total_visitors=lambda x: x.sum(min_count=1), valid_months='count').reset_index()
    s['complete_year'] = s['valid_months'] == 12
    return s.sort_values(['attraction','year']).reset_index(drop=True)


def calculate_growth_rate(df):
    s = analyze_yearly_trend(df)
    g = s.groupby('attraction')
    previous = g['total_visitors'].shift()
    comparable = (s['year'] - g['year'].shift() == 1) & s['complete_year'] & g['complete_year'].shift().eq(True) & previous.gt(0)
    s['growth_rate_pct'] = ((s['total_visitors'] - previous) / previous.replace(0, np.nan) * 100).where(comparable)
    return s


def analyze_peak_offpeak(df):
    """以各曆月跨年平均比較；保留並列旺淡季及有效年數。"""
    s = analyze_monthly_average(df).dropna(subset=['average_visitors']).copy()
    g = s.groupby('attraction')['average_visitors']
    s['peak'] = s['average_visitors'].eq(g.transform('max'))
    s['offpeak'] = s['average_visitors'].eq(g.transform('min'))
    return s[s['peak'] | s['offpeak']].reset_index(drop=True)


def _correlation(x, y):
    paired = pd.DataFrame({'x': x, 'y': y}).dropna()
    n = len(paired)
    if n < 3 or paired['x'].nunique() < 2 or paired['y'].nunique() < 2:
        return np.nan, n
    return paired['x'].corr(paired['y']), n


def analyze_correlation(df):
    """Week 8：corr()，逐景點計算，使用有效配對，不補零。"""
    rows = []
    for (site, cat), g in df.groupby(['attraction','category']):
        for factor in ['temperature','rainfall']:
            r, n = _correlation(g[factor], g['visitors'])
            rows.append([site,cat,factor,r,n])
    return pd.DataFrame(rows, columns=['attraction','category','factor','pearson_r','valid_pairs'])


def correlation_matrix(df, attraction):
    """提供 D 畫熱力圖；指定單一景點，避免混合不同景點規模。"""
    g = df[df['attraction'] == attraction][['temperature','rainfall','visitors']]
    return g.corr(min_periods=3)


def compare_attractions(df):
    s = analyze_correlation(df)
    s['abs_r'] = s['pearson_r'].abs()
    return s.sort_values(['factor','abs_r'], ascending=[True,False]).reset_index(drop=True)


def analyze_seasonal_trend(df):
    s = df.copy()
    season = {12:'冬',1:'冬',2:'冬',3:'春',4:'春',5:'春',6:'夏',7:'夏',8:'夏',9:'秋',10:'秋',11:'秋'}
    s['season'] = s['month'].map(season)
    return s.groupby(['attraction','season'])['visitors'].agg(
        average_visitors='mean', valid_months='count').reset_index()


def compare_rainfall_levels(df):
    """依每景點有效配對月份的雨量中位數分組，門檻非氣象署雨量分級。"""
    rows = []
    for site, g in df.groupby('attraction'):
        g = g.dropna(subset=['rainfall','visitors'])
        if g.empty:
            continue
        threshold = g['rainfall'].median()
        for label, subset in [('低於或等於中位數', g[g['rainfall'] <= threshold]), ('高於中位數',g[g['rainfall'] > threshold])]:
            rows.append([site,label,threshold,len(subset),subset['visitors'].mean()])
    return pd.DataFrame(rows,columns=['attraction','rainfall_group','threshold_mm','valid_months','average_visitors'])


def compare_attraction_types(df):
    """先算個別景點 r，再按類型描述；不將月份當獨立景點樣本。"""
    s = analyze_correlation(df)
    return s.groupby(['category','factor'])['pearson_r'].agg(
        mean_r='mean', valid_attractions='count', min_r='min', max_r='max').reset_index()


def generate_travel_suggestions(df):
    """只提供歷史月平均作參考，不預測未來。"""
    return df.groupby(['attraction','month']).agg(
        average_visitors=('visitors','mean'), average_rainfall=('rainfall','mean'),
        valid_visitor_years=('visitors','count'), valid_rainfall_years=('rainfall','count')
    ).reset_index()


def run_all_analysis(df):
    """D 的統一呼叫入口：輸入 DataFrame，回傳 dict[str, DataFrame]。無 GUI 或寫檔副作用。"""
    df = validate_data(df)
    return {
        'attraction_summary': rank_attractions(df),
        'descriptive_statistics': calculate_descriptive_statistics(df),
        'monthly_summary': analyze_monthly_trend(df),
        'monthly_average': analyze_monthly_average(df),
        'yearly_summary': calculate_growth_rate(df),
        'peak_offpeak': analyze_peak_offpeak(df),
        'correlation_results': analyze_correlation(df),
        'correlation_comparison': compare_attractions(df),
        'seasonal_summary': analyze_seasonal_trend(df),
        'rainfall_comparison': compare_rainfall_levels(df),
        'category_comparison': compare_attraction_types(df),
        'travel_reference': generate_travel_suggestions(df),
    }


def export_results(results, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, table in results.items():
        table.to_csv(output_dir / f'{name}.csv', index=False, encoding='utf-8-sig')


def main():
    parser = argparse.ArgumentParser(description='C 組員獨立測試')
    parser.add_argument('--input', default=str(ROOT/'data'/'demo_data.csv'))
    parser.add_argument('--output', default=None)
    args = parser.parse_args()
    path = Path(args.input)
    demo = path.resolve() == (ROOT/'data'/'demo_data.csv').resolve()
    results = run_all_analysis(load_data(path))
    out = args.output or ROOT/'output'/('demo' if demo else 'formal')
    export_results(results, out)
    print('模擬資料，非研究結果' if demo else '請確認輸入為 B 驗證的正式資料')
    print(results['attraction_summary'].to_string(index=False))
    print(f'已輸出 {len(results)} 份 CSV：{out}')


if __name__ == '__main__':
    main()
