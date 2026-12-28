"""C 組員：統計分析。analyze_data 遵守小組 README；run_all_analysis 保留進階分析。"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
# 正式共用輸入：六欄；舊版欄名也可正常使用。
GROUP_COLUMNS = ['attraction_name', 'year', 'month', 'visitors',
                 'average_temperature_c', 'rainfall_mm']
ALIASES = {'attraction_name': 'attraction',
           'average_temperature_c': 'temperature', 'rainfall_mm': 'rainfall'}
REQUIRED = ['attraction', 'year', 'month', 'visitors', 'temperature', 'rainfall']


def validate_data(df, category_map=None):
    """檢查 B 交付的六欄格式。可選擇傳入已確認的景點分類字典。"""
    df = df.copy()
    for source, target in ALIASES.items():
        if source in df.columns and target in df.columns:
            if not (df[source].eq(df[target]) |
                    (df[source].isna() & df[target].isna())).fillna(False).all():
                raise ValueError(f'{source} 與 {target} 資料不一致')
            df = df.drop(columns=source)
        elif source in df.columns:
            df = df.rename(columns={source: target})

    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f'缺少欄位：{sorted(missing)}')
    # category 與 station_id 非共同必填欄位，不猜測未提供的資訊。
    df['attraction'] = df['attraction'].astype('string').str.strip()
    if 'category' not in df.columns:
        df['category'] = pd.NA
    if category_map is not None:
        mapped = df['attraction'].map(category_map)
        df['category'] = mapped.combine_first(df['category'])
    df['category'] = df['category'].astype('string').str.strip().replace('', pd.NA)
    # 保留其他分析所需的分組，但未分類不納入類型比較。
    df['category'] = df['category'].fillna('未分類')
    if 'station_id' not in df.columns:
        df['station_id'] = pd.NA
    df['station_id'] = df['station_id'].astype('string').str.strip()
    for col in ['year', 'month', 'visitors', 'temperature', 'rainfall']:
        original = df[col]
        df[col] = pd.to_numeric(original, errors='coerce').astype('float64')
        if (original.notna() & df[col].isna()).any() or np.isinf(df[col].dropna()).any():
            raise ValueError(f'{col} 含非數字或無限值，請 B 檢查')
    if df[['attraction', 'year', 'month']].isna().any().any() or (df['attraction'] == '').any():
        raise ValueError('景點、年份及月份不可缺失')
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
    df = validate_data(df)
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
    s = s[s['category'] != '未分類']
    return s.groupby(['category','factor'])['pearson_r'].agg(
        mean_r='mean', valid_attractions='count', min_r='min', max_r='max').reset_index()


def generate_travel_suggestions(df):
    """只提供歷史月平均作參考，不預測未來。"""
    return df.groupby(['attraction','month']).agg(
        average_visitors=('visitors','mean'), average_rainfall=('rainfall','mean'),
        valid_visitor_years=('visitors','count'), valid_rainfall_years=('rainfall','count')
    ).reset_index()


def _total_table(df, group_columns):
    """按指定欄位加總；整組皆缺值時，總人次保留缺失。"""
    return (df.groupby(group_columns, sort=True)['visitors']
            .sum(min_count=1).reset_index(name='total_visitors'))


def analyze_data(data):
    """小組共用介面：只回傳 README 約定的四個鍵與欄位。"""
    df = validate_data(data)
    totals = _total_table(df, ['attraction']).rename(
        columns={'attraction': 'attraction_name'})
    # 依總人次比較景點；固定欄位名不另加別名。
    totals = totals.sort_values('total_visitors', ascending=False).reset_index(drop=True)
    monthly = _total_table(df, ['year', 'month'])
    yearly = _total_table(df, ['year'])
    # 遵照共同規格：全體有效景點－月資料列的描述性相關。
    # 同月份天氣重複、景點規模不同；不可把此 r 當作獨立樣本推論或因果。
    correlations = []
    for name, col in [('average_temperature_c', 'temperature'),
                      ('rainfall_mm', 'rainfall')]:
        r, _ = _correlation(df[col], df['visitors'])
        correlations.append([name, r])
    return {
        'attraction_totals': totals,
        'monthly_totals': monthly,
        'yearly_totals': yearly,
        'weather_correlations': pd.DataFrame(
            correlations, columns=['weather_factor', 'pearson_r'])
    }


def analyze_group_monthly_average(df):
    """先加總各景點每年月人次，再依曆月平均；只比較景點及有效資料均完整的月份。"""
    monthly = _total_table(df, ['year', 'month'])
    count = (df.groupby(['year','month'])['visitors'].count()
             .reset_index(name='valid_attractions'))
    monthly = monthly.merge(count, on=['year','month'])
    monthly = monthly[monthly['valid_attractions'] == df['attraction'].nunique()]
    return monthly.groupby('month')['total_visitors'].agg(
        average_total_visitors='mean', valid_years='count').reset_index()

def analyze_yearly_excluding_chikan(df):
    """比較全部景點與排除赤崁樓的年度人次及成長率。"""

    columns = [
        'year', 'all_attractions', 'excluding_chikan',
        'all_growth_rate', 'excluding_chikan_growth_rate'
    ]

    if not df['attraction'].eq('赤崁樓').any():
        return pd.DataFrame(columns=columns)

    years = pd.Index(range(2023, 2026), name='year')

    def yearly_totals(data):
        total = data.groupby('year')['visitors'].sum(min_count=1)
        count = data.groupby('year')['visitors'].count()
        expected = data['attraction'].nunique() * 12
        return total.where(count.eq(expected)).reindex(years)

    result = pd.DataFrame({
        'all_attractions': yearly_totals(df),
        'excluding_chikan': yearly_totals(
            df[df['attraction'] != '赤崁樓']
        )
    })

    for source, target in [
        ('all_attractions', 'all_growth_rate'),
        ('excluding_chikan', 'excluding_chikan_growth_rate')
    ]:
        result[target] = (
            result[source].pct_change(fill_method=None) * 100
        ).where(result[source].shift().gt(0))

    return result.reset_index().round(2)

def run_all_analysis(df, category_map=None):
    """進階分析入口。保留舊版的輸出格式；不影響小組 analyze_data() 契約。"""
    df = validate_data(df, category_map=category_map)
    return {
        'attraction_summary': rank_attractions(df),
        'descriptive_statistics': calculate_descriptive_statistics(df),
        'monthly_summary': analyze_monthly_trend(df),
        'monthly_average': analyze_monthly_average(df),
        'group_monthly_average': analyze_group_monthly_average(df),
        'yearly_summary': calculate_growth_rate(df),
        'yearly_excluding_chikan': analyze_yearly_excluding_chikan(df),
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


def self_test():
    """可重現的小型模擬測試，不需正式 CSV 或網路。"""
    sample = pd.DataFrame([
        ['測試景點', 2023, 1, 1000, 10, 30],
        ['測試景點', 2023, 2, 2000, 20, 20],
        ['測試景點', 2023, 3, 3000, 30, 10],
    ], columns=GROUP_COLUMNS)
    basic = analyze_data(sample)
    assert list(basic) == ['attraction_totals', 'monthly_totals',
                           'yearly_totals', 'weather_correlations']
    assert list(basic['attraction_totals']) == ['attraction_name', 'total_visitors']
    assert list(basic['monthly_totals']) == ['year', 'month', 'total_visitors']
    assert list(basic['yearly_totals']) == ['year', 'total_visitors']
    assert list(basic['weather_correlations']) == ['weather_factor', 'pearson_r']
    assert basic['attraction_totals'].iloc[0]['total_visitors'] == 6000
    assert np.allclose(basic['weather_correlations']['pearson_r'], [1, -1])
    advanced = run_all_analysis(sample)
    assert advanced['attraction_summary'].iloc[0]['average_visitors'] == 2000
    assert np.isclose(advanced['attraction_summary'].iloc[0]['std_visitors'],
                      np.sqrt(2000000 / 3))
    assert advanced['category_comparison'].empty
    assert not run_all_analysis(sample, {'測試景點': '測試類型'})['category_comparison'].empty
    missing = sample.copy()
    missing.loc[0, 'rainfall_mm'] = np.nan
    a = run_all_analysis(missing)['correlation_results']
    assert a['valid_pairs'].tolist() == [3, 2]
    assert pd.isna(a.loc[a.factor == 'rainfall','pearson_r']).all()
    zero = sample.copy()
    zero['visitors'] = 0
    assert analyze_data(zero)['weather_correlations']['pearson_r'].isna().all()
    all_missing = sample.copy()
    all_missing['visitors'] = np.nan
    assert analyze_data(all_missing)['attraction_totals']['total_visitors'].isna().all()
    try:
        analyze_data(pd.concat([sample, sample.iloc[:1]], ignore_index=True))
    except ValueError:
        pass
    else:
        raise AssertionError('重複景點年月未被偵測')
    assert all(v.empty for k, v in analyze_data(sample.iloc[:0]).items()
               if k != 'weather_correlations')
    full = pd.DataFrame([
        ['測試景點', y, m, n, 20, 10]
        for y, n in [(2023, 1000), (2024, 1200)] for m in range(1, 13)
    ], columns=GROUP_COLUMNS)
    assert np.isclose(run_all_analysis(full)['yearly_summary'].iloc[1]['growth_rate_pct'], 20)
    assert pd.isna(run_all_analysis(full.iloc[:-1])['yearly_summary'].iloc[1]['growth_rate_pct'])
    old = sample.rename(columns=ALIASES)
    assert analyze_data(old)['attraction_totals'].equals(basic['attraction_totals'])
    print('所有內建測試通過（模擬資料，非正式研究成果）。')


def main():
    parser = argparse.ArgumentParser(description='C 組員獨立測試')
    parser.add_argument('--input', default=str(ROOT/'data'/'final_data.csv'))
    parser.add_argument('--categories', help='選用：經小組確認的景點分類 JSON 檔')
    parser.add_argument('--self-test', action='store_true', help='執行內建測試')
    parser.add_argument('--output', default=None)
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    path = Path(args.input)
    data = load_data(path)
    if data.empty:
        parser.error('輸入 CSV 只有欄位或沒有資料，請等待 B 提供整合檔案。')
    category_map = None
    if args.categories:
        import json
        with open(args.categories, encoding='utf-8-sig') as f:
            category_map = json.load(f)
        if not isinstance(category_map, dict):
            parser.error('分類 JSON 須為景點名稱對應分類的字典。')
    results = {**analyze_data(data), **run_all_analysis(data, category_map)}
    out = args.output or ROOT/'output'/'analysis'
    export_results(results, out)
    print('請確認輸入資料來源及 B 的驗證狀態；測試資料不可用於正式研究。')
    if results['category_comparison'].empty:
        print('未提供已確認的景點分類；類型比較暫無結果。')
    print(results['attraction_summary'].to_string(index=False))
    print(f'已輸出 {len(results)} 份 CSV：{out}')


if __name__ == '__main__':
    main()
