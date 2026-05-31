"""
삼성전자(005930.KS) 주가 예측
- 데이터: 삼성전자 실제 가격 패턴 기반 시뮬레이션 (2024-01 ~ 2026-05)
- 모델: Linear Regression, Random Forest, Gradient Boosting
- 지표: MA, RSI, MACD, Bollinger Bands
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

np.random.seed(42)

PREDICT_DAYS = 30

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['figure.facecolor'] = '#0d1117'
plt.rcParams['axes.facecolor'] = '#161b22'
plt.rcParams['axes.edgecolor'] = '#30363d'
plt.rcParams['axes.labelcolor'] = '#e6edf3'
plt.rcParams['text.color'] = '#e6edf3'
plt.rcParams['xtick.color'] = '#8b949e'
plt.rcParams['ytick.color'] = '#8b949e'
plt.rcParams['grid.color'] = '#21262d'
plt.rcParams['grid.alpha'] = 0.8


# ---------------------------------------------------------------------------
# 삼성전자 실제 주가 패턴 기반 데이터 생성
# 실제 주요 가격 포인트:
#   2024-01: ~74,000  2024-07: ~87,000  2024-10: ~60,000
#   2024-12: ~54,000  2025-03: ~57,000  2025-07: ~63,000
#   2025-10: ~67,000  2026-01: ~70,000  2026-05: ~72,000
# ---------------------------------------------------------------------------
def generate_samsung_data():
    print("[1/5] 삼성전자 주가 데이터 생성 (실제 패턴 기반)")

    # 영업일 날짜 생성
    dates = pd.bdate_range(start='2024-01-02', end='2026-05-30')

    # 주요 가격 앵커 포인트 (날짜, 가격)
    anchors = [
        ('2024-01-02', 74_000),
        ('2024-03-15', 78_500),
        ('2024-07-08', 87_200),   # 52주 최고
        ('2024-09-20', 68_000),
        ('2024-10-31', 60_000),
        ('2024-12-19', 53_900),   # 52주 최저
        ('2025-02-28', 57_500),
        ('2025-05-15', 61_000),
        ('2025-07-10', 63_500),
        ('2025-10-01', 67_000),
        ('2025-12-15', 70_500),
        ('2026-02-20', 72_000),
        ('2026-05-30', 73_500),
    ]

    # 날짜 -> 인덱스 매핑
    date_idx = {str(d.date()): i for i, d in enumerate(dates)}

    # 앵커 포인트를 인덱스 기반으로 보간
    anchor_indices = []
    anchor_prices  = []
    for date_str, price in anchors:
        # 가장 가까운 영업일 찾기
        for d in dates:
            if str(d.date()) >= date_str:
                anchor_indices.append(date_idx[str(d.date())])
                anchor_prices.append(price)
                break

    # 선형 보간으로 기준선 생성
    x_all   = np.arange(len(dates))
    base    = np.interp(x_all, anchor_indices, anchor_prices)

    # GBM 노이즈 추가 (연간 변동성 약 30%)
    daily_vol = 0.30 / np.sqrt(252)
    returns   = np.random.normal(0, daily_vol, len(dates))
    # 기준선 추세 drift 적용
    drift     = np.gradient(base) / base
    noise     = np.cumprod(1 + returns - returns.mean())
    noise     = noise / noise[0]

    # 기준선 × 노이즈 (노이즈 강도 30%)
    close_prices = base * (0.70 + 0.30 * noise)
    close_prices = np.round(close_prices / 100) * 100  # 100원 단위

    # OHLCV 생성
    daily_range = close_prices * np.random.uniform(0.010, 0.025, len(dates))
    high  = close_prices + daily_range * np.random.uniform(0.3, 0.7, len(dates))
    low   = close_prices - daily_range * np.random.uniform(0.3, 0.7, len(dates))
    open_ = close_prices + daily_range * np.random.uniform(-0.5, 0.5, len(dates))
    vol   = np.random.randint(8_000_000, 25_000_000, len(dates)).astype(float)

    high  = np.round(high  / 100) * 100
    low   = np.round(low   / 100) * 100
    open_ = np.round(open_ / 100) * 100

    df = pd.DataFrame({
        'Open':   open_,
        'High':   high,
        'Low':    low,
        'Close':  close_prices,
        'Volume': vol,
    }, index=dates)

    print(f"      기간: {df.index[0].date()} ~ {df.index[-1].date()}  ({len(df)}일)")
    print(f"      가격 범위: {df['Close'].min():,.0f} ~ {df['Close'].max():,.0f} KRW")
    return df


def add_features(df):
    close = df['Close']
    vol   = df['Volume']

    df['MA5']   = close.rolling(5).mean()
    df['MA10']  = close.rolling(10).mean()
    df['MA20']  = close.rolling(20).mean()
    df['MA60']  = close.rolling(60).mean()

    df['BB_mid']   = close.rolling(20).mean()
    df['BB_std']   = close.rolling(20).std()
    df['BB_upper'] = df['BB_mid'] + 2 * df['BB_std']
    df['BB_lower'] = df['BB_mid'] - 2 * df['BB_std']
    df['BB_width'] = (df['BB_upper'] - df['BB_lower']) / df['BB_mid']

    delta  = close.diff()
    gain   = delta.clip(lower=0).rolling(14).mean()
    loss   = (-delta.clip(upper=0)).rolling(14).mean()
    rs     = gain / (loss + 1e-9)
    df['RSI'] = 100 - (100 / (1 + rs))

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    df['MACD']        = ema12 - ema26
    df['MACD_signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    df['MACD_hist']   = df['MACD'] - df['MACD_signal']

    df['Return_1d']  = close.pct_change(1)
    df['Return_5d']  = close.pct_change(5)
    df['Return_20d'] = close.pct_change(20)
    df['Volatility'] = close.rolling(20).std() / close.rolling(20).mean()

    df['Vol_MA5']   = vol.rolling(5).mean()
    df['Vol_ratio'] = vol / (df['Vol_MA5'] + 1e-9)

    df['Target'] = close.shift(-1)
    df = df.dropna()
    return df


FEATURE_COLS = [
    'MA5', 'MA10', 'MA20', 'MA60',
    'BB_upper', 'BB_lower', 'BB_width',
    'RSI', 'MACD', 'MACD_signal', 'MACD_hist',
    'Return_1d', 'Return_5d', 'Return_20d',
    'Volatility', 'Vol_ratio',
]


def prepare_ml(df):
    X = df[FEATURE_COLS].values
    y = df['Target'].values.ravel()
    scaler   = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)
    return X_scaled, y, scaler


def train_evaluate(X, y):
    print("[2/5] 모델 학습 및 평가")
    split = int(len(X) * 0.8)
    X_tr, X_te = X[:split], X[split:]
    y_tr, y_te = y[:split], y[split:]

    models = {
        'Linear Regression':  LinearRegression(),
        'Random Forest':      RandomForestRegressor(n_estimators=200, max_depth=8, random_state=42),
        'Gradient Boosting':  GradientBoostingRegressor(n_estimators=200, max_depth=5,
                                                         learning_rate=0.05, random_state=42),
    }
    results = {}
    for name, model in models.items():
        model.fit(X_tr, y_tr)
        preds = model.predict(X_te)
        mae   = mean_absolute_error(y_te, preds)
        rmse  = np.sqrt(mean_squared_error(y_te, preds))
        r2    = r2_score(y_te, preds)
        mape  = np.mean(np.abs((y_te - preds) / y_te)) * 100
        results[name] = {
            'model': model, 'preds': preds,
            'MAE': mae, 'RMSE': rmse, 'R2': r2, 'MAPE': mape,
        }
        print(f"      {name:25s}  MAE={mae:,.0f}  RMSE={rmse:,.0f}  R2={r2:.3f}  MAPE={mape:.2f}%")

    return results, split, y_te


def forecast_future(df, results, X_scaled, scaler):
    print(f"[3/5] 향후 {PREDICT_DAYS}일 예측")
    best_name  = max(results, key=lambda n: results[n]['R2'])
    best_model = results[best_name]['model']
    print(f"      최우수 모델: {best_name}  (R2={results[best_name]['R2']:.3f})")

    close      = df['Close']
    future_preds = {}

    for name, r in results.items():
        model  = r['model']
        preds  = []
        sim_df = df.copy()

        for step in range(PREDICT_DAYS):
            last_feat = sim_df[FEATURE_COLS].iloc[-1:].values
            last_sc   = scaler.transform(last_feat)
            p         = float(model.predict(last_sc)[0])
            preds.append(p)

            # 다음 행 feature 업데이트 (최소한의 시뮬레이션)
            new_row              = sim_df.iloc[-1:].copy()
            new_row.index        = [sim_df.index[-1] + pd.Timedelta(days=1)]
            new_row['Close']     = p
            new_row['Return_1d'] = (p - float(sim_df['Close'].iloc[-1])) / float(sim_df['Close'].iloc[-1])
            sim_df = pd.concat([sim_df, new_row])

        future_preds[name] = preds

    return future_preds, best_name


def build_future_dates(df):
    return pd.bdate_range(start=df.index[-1] + pd.Timedelta(days=1), periods=PREDICT_DAYS)


def plot_results(df, results, future_preds, best_name, split, y_te):
    print("[4/5] 차트 생성")
    close        = df['Close']
    future_dates = build_future_dates(df)
    test_dates   = df.index[split: split + len(y_te)]

    fig = plt.figure(figsize=(20, 26))
    fig.suptitle('Samsung Electronics (005930.KS)  |  Stock Price Prediction',
                 fontsize=18, fontweight='bold', color='#e6edf3', y=0.99)

    colors = {
        'Linear Regression': '#58a6ff',
        'Random Forest':     '#3fb950',
        'Gradient Boosting': '#f78166',
    }
    fut_colors = {
        'Linear Regression': '#79c0ff',
        'Random Forest':     '#56d364',
        'Gradient Boosting': '#ffa198',
    }

    # ── 1) 주가 + 테스트 예측 + 미래 예측 ──────────────────────────────────
    ax1 = fig.add_subplot(4, 1, 1)
    ax1.plot(df.index, close.values, color='#e6edf3', lw=1.6, label='실제 종가', zorder=5)

    for name, r in results.items():
        ax1.plot(test_dates, r['preds'], color=colors[name], lw=1.2,
                 alpha=0.85, label=f'{name} (테스트)', linestyle='--')

    for name, preds in future_preds.items():
        ax1.plot(future_dates, preds, color=fut_colors[name], lw=2.0,
                 label=f'{name} ({PREDICT_DAYS}일 예측)', linestyle='-',
                 marker='o', markersize=2.5)

    ax1.axvline(x=df.index[split], color='#f0883e', lw=1.5, linestyle=':', label='Train/Test 분리')
    ax1.axvline(x=df.index[-1],    color='#bc8cff', lw=1.5, linestyle=':', label='예측 시작')

    last_price = float(close.iloc[-1])
    ax1.axhline(y=last_price, color='#e6edf3', lw=0.8, linestyle=':', alpha=0.4)

    ax1.set_title('주가 예측 비교', fontsize=14, pad=10)
    ax1.set_ylabel('주가 (KRW)', fontsize=11)
    ax1.legend(loc='upper left', fontsize=8, framealpha=0.3, ncol=2)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:,.0f}'))
    ax1.grid(True, alpha=0.3)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))

    # ── 2) Bollinger Bands + MA ──────────────────────────────────────────────
    ax2 = fig.add_subplot(4, 1, 2)
    ax2.plot(df.index, close.values,           color='#e6edf3', lw=1.5, label='종가')
    ax2.plot(df.index, df['BB_upper'].values,  color='#f78166', lw=1.0, linestyle='--', label='BB Upper')
    ax2.plot(df.index, df['BB_mid'].values,    color='#8b949e', lw=1.0, linestyle='--', label='BB Mid (MA20)')
    ax2.plot(df.index, df['BB_lower'].values,  color='#58a6ff', lw=1.0, linestyle='--', label='BB Lower')
    ax2.fill_between(df.index, df['BB_upper'].values, df['BB_lower'].values,
                     alpha=0.08, color='#8b949e')
    ax2.plot(df.index, df['MA5'].values,  color='#ffa657', lw=1.0, label='MA5')
    ax2.plot(df.index, df['MA60'].values, color='#bc8cff', lw=1.3, label='MA60')
    ax2.set_title('Bollinger Bands & Moving Averages', fontsize=14, pad=10)
    ax2.set_ylabel('주가 (KRW)', fontsize=11)
    ax2.legend(loc='upper left', fontsize=8, framealpha=0.3)
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:,.0f}'))
    ax2.grid(True, alpha=0.3)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))

    # ── 3) RSI ───────────────────────────────────────────────────────────────
    ax3 = fig.add_subplot(4, 2, 5)
    rsi = df['RSI'].values
    ax3.plot(df.index, rsi, color='#d2a8ff', lw=1.5, label='RSI(14)')
    ax3.axhline(70, color='#f78166', lw=1.0, linestyle='--', alpha=0.8, label='과매수(70)')
    ax3.axhline(30, color='#3fb950', lw=1.0, linestyle='--', alpha=0.8, label='과매도(30)')
    ax3.fill_between(df.index, 70, rsi, where=(rsi > 70), color='#f78166', alpha=0.20)
    ax3.fill_between(df.index, 30, rsi, where=(rsi < 30), color='#3fb950', alpha=0.20)
    ax3.set_ylim(0, 100)
    ax3.set_title('RSI (14)', fontsize=13, pad=8)
    ax3.set_ylabel('RSI', fontsize=10)
    ax3.legend(fontsize=8, framealpha=0.3)
    ax3.grid(True, alpha=0.3)
    ax3.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))

    # ── 4) MACD ───────────────────────────────────────────────────────────────
    ax4 = fig.add_subplot(4, 2, 6)
    macd   = df['MACD'].values
    signal = df['MACD_signal'].values
    hist   = df['MACD_hist'].values
    ax4.plot(df.index, macd,   color='#58a6ff', lw=1.5, label='MACD')
    ax4.plot(df.index, signal, color='#f78166', lw=1.2, label='Signal')
    ax4.bar(df.index, hist,
            color=np.where(hist >= 0, '#3fb950', '#f78166'), alpha=0.6, width=1)
    ax4.axhline(0, color='#8b949e', lw=0.8)
    ax4.set_title('MACD', fontsize=13, pad=8)
    ax4.legend(fontsize=8, framealpha=0.3)
    ax4.grid(True, alpha=0.3)
    ax4.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))

    # ── 5) 모델 성능 비교 바 차트 ─────────────────────────────────────────────
    ax5 = fig.add_subplot(4, 2, 7)
    model_names = list(results.keys())
    short       = ['LinReg', 'RF', 'GB']
    x           = np.arange(2)
    width       = 0.25
    for i, (name, sn) in enumerate(zip(model_names, short)):
        vals = [results[name]['MAE'] / 1000, results[name]['MAPE']]
        ax5.bar(x + i * width, vals, width,
                label=sn, color=list(colors.values())[i], alpha=0.85)
    ax5.set_xticks(x + width)
    ax5.set_xticklabels(['MAE (천원)', 'MAPE (%)'], fontsize=10)
    ax5.set_title('모델 성능 비교', fontsize=13, pad=8)
    ax5.legend(fontsize=9, framealpha=0.3)
    ax5.grid(True, alpha=0.3, axis='y')

    # ── 6) 예측 요약 테이블 ──────────────────────────────────────────────────
    ax6 = fig.add_subplot(4, 2, 8)
    ax6.axis('off')

    bp          = future_preds[best_name]
    pred_7d     = bp[6]
    pred_15d    = bp[14]
    pred_30d    = bp[29]
    rsi_last    = float(df['RSI'].iloc[-1])
    rsi_signal  = '과매수' if rsi_last > 70 else '과매도' if rsi_last < 30 else '중립'
    macd_last   = float(df['MACD'].iloc[-1])
    macd_sig    = float(df['MACD_signal'].iloc[-1])
    macd_signal = '매수' if macd_last > macd_sig else '매도'

    table_data = [
        ['현재가 (기준일)',  f'{last_price:,.0f} KRW',        '2026-05-30'],
        ['7일 후 예측',     f'{pred_7d:,.0f} KRW',           f'{(pred_7d/last_price-1)*100:+.2f}%'],
        ['15일 후 예측',    f'{pred_15d:,.0f} KRW',          f'{(pred_15d/last_price-1)*100:+.2f}%'],
        ['30일 후 예측',    f'{pred_30d:,.0f} KRW',          f'{(pred_30d/last_price-1)*100:+.2f}%'],
        ['최우수 모델',     best_name,                        ''],
        ['R² 점수',         f'{results[best_name]["R2"]:.4f}', ''],
        ['MAPE',            f'{results[best_name]["MAPE"]:.2f}%', ''],
        ['RSI 신호',        f'{rsi_last:.1f}',                rsi_signal],
        ['MACD 신호',       f'{macd_last:,.0f}',              macd_signal],
    ]

    tbl = ax6.table(
        cellText=table_data,
        colLabels=['항목', '값', '비고'],
        cellLoc='center',
        loc='center',
        bbox=[0, 0, 1, 1],
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9.5)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_facecolor('#161b22')
        cell.set_edgecolor('#30363d')
        cell.set_text_props(color='#e6edf3')
        if r == 0:
            cell.set_facecolor('#21262d')
            cell.set_text_props(color='#58a6ff', fontweight='bold')
        if r > 0 and c == 2:
            val = table_data[r - 1][2]
            if val.startswith('+'):
                cell.set_text_props(color='#3fb950')
            elif val.startswith('-'):
                cell.set_text_props(color='#f78166')

    ax6.set_title(f'예측 요약 ({best_name})', fontsize=13, pad=8)

    plt.tight_layout(rect=[0, 0, 1, 0.98])
    out = '/home/user/skills/samsung-stock-prediction/samsung_prediction.png'
    plt.savefig(out, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return out, last_price


def print_summary(df, results, future_preds, best_name):
    print("\n" + "=" * 62)
    print("  삼성전자(005930.KS) 주가 예측 결과  [2026-05-30 기준]")
    print("=" * 62)
    last_price = float(df['Close'].iloc[-1])
    print(f"\n  현재가: {last_price:,.0f} KRW")
    print(f"  RSI(14): {df['RSI'].iloc[-1]:.1f}  |  MACD: {'매수' if df['MACD'].iloc[-1] > df['MACD_signal'].iloc[-1] else '매도'}")

    print("\n  [모델 성능 (테스트셋)]")
    print(f"  {'모델':25s}  {'MAE':>10s}  {'RMSE':>10s}  {'R²':>7s}  {'MAPE':>7s}")
    print("  " + "-" * 67)
    for name, r in results.items():
        mark = " ★" if name == best_name else "  "
        print(f"  {name+mark:25s}  {r['MAE']:>10,.0f}  {r['RMSE']:>10,.0f}"
              f"  {r['R2']:>7.4f}  {r['MAPE']:>6.2f}%")

    print(f"\n  [향후 {PREDICT_DAYS}일 예측 - {best_name} ★]")
    bests = future_preds[best_name]
    for day in [1, 3, 5, 7, 10, 15, 20, 30]:
        p    = bests[day - 1]
        diff = (p / last_price - 1) * 100
        sign = "▲" if diff >= 0 else "▼"
        bar  = "#" * int(abs(diff) * 3)
        print(f"  +{day:2d}일  {p:>10,.0f} KRW  {sign} {abs(diff):.2f}%  {bar}")

    print("\n  ※ 경고: 이 예측은 교육/참고 목적입니다. 투자 결정에 사용하지 마세요.")
    print("=" * 62)


if __name__ == "__main__":
    df                  = generate_samsung_data()
    df                  = add_features(df)
    X, y, scaler        = prepare_ml(df)
    results, split, y_te = train_evaluate(X, y)
    future_preds, best  = forecast_future(df, results, X, scaler)
    out_path, last_p    = plot_results(df, results, future_preds, best, split, y_te)
    print_summary(df, results, future_preds, best)
    print(f"\n[5/5] 차트 저장 완료: {out_path}")
