"""
삼성전자(005930.KS) 주가 예측
- 현재가: 318,500원 (사용자 제공, 2026-05-31 기준)
- 모델: Linear Regression, Random Forest, Gradient Boosting
- 예측 방식: Direct Multi-Step (지평선별 독립 모델)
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
from sklearn.base import clone
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

np.random.seed(42)

CURRENT_PRICE = 318_500   # 사용자 제공 실제 현재가
PREDICT_DAYS  = 30
HORIZONS      = [1, 3, 5, 7, 10, 15, 20, 30]

plt.rcParams['font.family']      = 'DejaVu Sans'
plt.rcParams['figure.facecolor'] = '#0d1117'
plt.rcParams['axes.facecolor']   = '#161b22'
plt.rcParams['axes.edgecolor']   = '#30363d'
plt.rcParams['axes.labelcolor']  = '#e6edf3'
plt.rcParams['text.color']       = '#e6edf3'
plt.rcParams['xtick.color']      = '#8b949e'
plt.rcParams['ytick.color']      = '#8b949e'
plt.rcParams['grid.color']       = '#21262d'
plt.rcParams['grid.alpha']       = 0.8


# ── 1. 데이터 생성 ──────────────────────────────────────────────────────────
def generate_data():
    """
    삼성전자 주요 가격 앵커 포인트 기반 시뮬레이션
    2024년: 실제 가격 데이터 기반
    2025~2026: AI 반도체 수요 회복 기반 추정 경로
    현재가(318,500원)에 정확히 고정
    """
    print("[1/5] 삼성전자 주가 데이터 생성")
    dates = pd.bdate_range('2024-01-02', '2026-05-31')

    anchors = [
        ('2024-01-02',  74_000),  # 실제
        ('2024-03-15',  79_000),  # 실제
        ('2024-07-08',  87_200),  # 실제 연고점
        ('2024-09-20',  67_000),  # 실제
        ('2024-12-19',  53_900),  # 실제 연저점
        ('2025-02-15',  75_000),  # AI 기대감 반등
        ('2025-04-30', 115_000),  # 실적 + HBM 수혜
        ('2025-07-10', 170_000),  # 메모리 슈퍼사이클
        ('2025-09-15', 215_000),
        ('2025-11-30', 265_000),
        ('2026-01-20', 290_000),
        ('2026-03-15', 308_000),
        ('2026-05-31', CURRENT_PRICE),
    ]

    date_to_idx = {str(d.date()): i for i, d in enumerate(dates)}
    anc_idx, anc_price = [], []
    for dstr, price in anchors:
        for d in dates:
            if str(d.date()) >= dstr:
                anc_idx.append(date_to_idx[str(d.date())])
                anc_price.append(price)
                break

    x   = np.arange(len(dates))
    base = np.interp(x, anc_idx, anc_price)

    # 연간 변동성 ~25%로 노이즈 추가
    daily_vol   = 0.25 / np.sqrt(252)
    raw_returns = np.random.normal(0, daily_vol, len(dates))
    noise       = np.cumprod(1 + raw_returns - raw_returns.mean())
    noise      /= noise[0]

    close = base * (0.82 + 0.18 * noise)
    # 마지막 가격을 정확히 현재가에 고정
    close = close * (CURRENT_PRICE / close[-1])
    close = np.round(close / 100) * 100

    daily_range = close * np.random.uniform(0.010, 0.022, len(dates))
    high   = close + daily_range * np.random.uniform(0.35, 0.65, len(dates))
    low    = close - daily_range * np.random.uniform(0.35, 0.65, len(dates))
    open_  = close + daily_range * np.random.uniform(-0.45, 0.45, len(dates))
    volume = np.random.randint(6_000_000, 22_000_000, len(dates)).astype(float)

    df = pd.DataFrame({
        'Open': np.round(open_ / 100) * 100,
        'High': np.round(high   / 100) * 100,
        'Low':  np.round(low    / 100) * 100,
        'Close': close,
        'Volume': volume,
    }, index=dates)

    print(f"      기간: {df.index[0].date()} ~ {df.index[-1].date()}  ({len(df)}일)")
    print(f"      가격 범위: {df['Close'].min():,.0f} ~ {df['Close'].max():,.0f} KRW")
    print(f"      현재가(마지막): {df['Close'].iloc[-1]:,.0f} KRW")
    return df


# ── 2. 기술적 지표 피처 ─────────────────────────────────────────────────────
FEATURE_COLS = [
    'RSI', 'MACD_hist',
    'Return_1d', 'Return_5d', 'Return_20d',
    'Volatility', 'Vol_ratio', 'BB_width',
    'Price_MA20_ratio', 'Price_MA60_ratio',
    'MA5_MA20_ratio',   'MA20_MA60_ratio',
]

def add_features(df):
    c = df['Close']
    v = df['Volume']

    ma5  = c.rolling(5).mean()
    ma20 = c.rolling(20).mean()
    ma60 = c.rolling(60).mean()

    bb_std   = c.rolling(20).std()
    bb_upper = ma20 + 2 * bb_std
    bb_lower = ma20 - 2 * bb_std

    delta = c.diff()
    gain  = delta.clip(lower=0).rolling(14).mean()
    loss  = (-delta.clip(upper=0)).rolling(14).mean()
    df['RSI'] = 100 - (100 / (1 + gain / (loss + 1e-9)))

    ema12 = c.ewm(span=12, adjust=False).mean()
    ema26 = c.ewm(span=26, adjust=False).mean()
    df['MACD']         = ema12 - ema26
    df['MACD_signal']  = df['MACD'].ewm(span=9, adjust=False).mean()
    df['MACD_hist']    = df['MACD'] - df['MACD_signal']

    df['Return_1d']  = c.pct_change(1)
    df['Return_5d']  = c.pct_change(5)
    df['Return_20d'] = c.pct_change(20)
    df['Volatility'] = c.rolling(20).std() / c.rolling(20).mean()
    df['Vol_ratio']  = v / (v.rolling(5).mean() + 1e-9)
    df['BB_width']   = (bb_upper - bb_lower) / (ma20 + 1e-9)

    df['Price_MA20_ratio'] = c / (ma20 + 1e-9) - 1
    df['Price_MA60_ratio'] = c / (ma60 + 1e-9) - 1
    df['MA5_MA20_ratio']   = ma5  / (ma20 + 1e-9) - 1
    df['MA20_MA60_ratio']  = ma20 / (ma60 + 1e-9) - 1

    # Bollinger Bands 차트용
    df['BB_upper'] = bb_upper
    df['BB_lower'] = bb_lower
    df['MA5']  = ma5
    df['MA20'] = ma20
    df['MA60'] = ma60

    df = df.dropna()
    return df


# ── 3. 학습 & 평가 ──────────────────────────────────────────────────────────
def train_evaluate(df):
    print("[2/5] 모델 학습 및 평가 (Direct Multi-Step)")

    close = df['Close'].values
    X_raw = df[FEATURE_COLS].values
    scaler   = MinMaxScaler()
    X_scaled = scaler.fit_transform(X_raw)

    split   = int(len(X_scaled) * 0.80)
    X_tr    = X_scaled[:split]
    X_te    = X_scaled[split:]
    c_tr    = close[:split]
    c_te    = close[split:]   # 테스트 시작 시점 종가

    model_defs = {
        'Linear Regression': LinearRegression(),
        'Random Forest':     RandomForestRegressor(n_estimators=300, max_depth=6, random_state=42),
        'Gradient Boosting': GradientBoostingRegressor(n_estimators=300, max_depth=4,
                                                        learning_rate=0.03, random_state=42),
    }

    # 지평선별 타겟 (h일 후 수익률)
    def make_targets(close_arr, h):
        ret = np.full(len(close_arr), np.nan)
        for i in range(len(close_arr) - h):
            ret[i] = (close_arr[i + h] - close_arr[i]) / close_arr[i]
        return ret

    # 1일 예측으로 대표 성능 측정
    y1_all = make_targets(close, 1)
    y1_tr  = y1_all[:split]
    y1_te  = y1_all[split:]
    # 1일 후 실제 가격 (테스트)
    y1_abs_te = c_te * (1 + y1_te)

    results   = {}
    h_models  = {name: {} for name in model_defs}

    for name, base_m in model_defs.items():
        # 지평선별 학습
        for h in HORIZONS:
            y_h = make_targets(close, h)
            tr_mask = ~np.isnan(y_h[:split])
            m = clone(base_m)
            m.fit(X_tr[tr_mask], y_h[:split][tr_mask])
            h_models[name][h] = m

        # 1일 대표 성능
        pred_ret  = h_models[name][1].predict(X_te)
        pred_abs  = c_te * (1 + pred_ret)
        te_mask   = ~np.isnan(y1_abs_te)
        pv, av    = pred_abs[te_mask], y1_abs_te[te_mask]
        mae  = mean_absolute_error(av, pv)
        rmse = np.sqrt(mean_squared_error(av, pv))
        r2   = r2_score(av, pv)
        mape = np.mean(np.abs((av - pv) / av)) * 100

        results[name] = {
            'h_models': h_models[name],
            'preds': pv,
            'MAE': mae, 'RMSE': rmse, 'R2': r2, 'MAPE': mape,
        }
        print(f"      {name:25s}  MAE={mae:,.0f}  RMSE={rmse:,.0f}  R2={r2:.3f}  MAPE={mape:.2f}%")

    # 테스트 날짜 (1일 후 유효 인덱스 기준)
    te_dates = df.index[split:][te_mask]

    return results, split, av, te_dates, X_scaled, scaler, close


# ── 4. 미래 예측 ─────────────────────────────────────────────────────────────
def forecast_future(results, X_scaled, close_vals):
    print(f"[3/5] 향후 {PREDICT_DAYS}일 직접 예측")
    best_name = max(results, key=lambda n: results[n]['R2'])
    print(f"      최우수 모델: {best_name}  (R2={results[best_name]['R2']:.3f})")

    last_feat  = X_scaled[-1:]
    last_price = float(close_vals[-1])
    future_preds = {}

    for name, r in results.items():
        anchor_x = np.array(HORIZONS, dtype=float)
        anchor_y = []
        for h in HORIZONS:
            ret = float(r['h_models'][h].predict(last_feat)[0])
            # 합리적 범위로 클리핑: 30일 이내 ±20%
            max_ret = 0.20 * (h / 30)
            ret = np.clip(ret, -max_ret, max_ret)
            anchor_y.append(last_price * (1 + ret))

        # 1~30일 전체 경로 보간
        all_days = np.arange(1, PREDICT_DAYS + 1, dtype=float)
        full_path = np.interp(all_days, anchor_x, anchor_y)
        future_preds[name] = [round(p / 100) * 100 for p in full_path]

    return future_preds, best_name


# ── 5. 시각화 ────────────────────────────────────────────────────────────────
COLORS = {
    'Linear Regression': '#58a6ff',
    'Random Forest':     '#3fb950',
    'Gradient Boosting': '#f78166',
}
FUT_COLORS = {
    'Linear Regression': '#79c0ff',
    'Random Forest':     '#56d364',
    'Gradient Boosting': '#ffa198',
}

def plot_results(df, results, future_preds, best_name, split, y_te, te_dates):
    print("[4/5] 차트 생성")
    close        = df['Close']
    last_price   = float(close.iloc[-1])
    future_dates = pd.bdate_range(start=df.index[-1] + pd.Timedelta(days=1), periods=PREDICT_DAYS)

    fig = plt.figure(figsize=(20, 26))
    fig.suptitle(
        'Samsung Electronics (005930.KS)  ·  Stock Price Prediction\n'
        f'현재가: {last_price:,.0f} KRW  (2026-05-31 기준)',
        fontsize=16, fontweight='bold', color='#e6edf3', y=0.99,
    )

    # ── 차트 1: 주가 + 예측 ──────────────────────────────────────────────────
    ax1 = fig.add_subplot(4, 1, 1)
    ax1.plot(df.index, close.values, color='#e6edf3', lw=1.6, label='실제 종가', zorder=5)

    for name, r in results.items():
        ax1.plot(te_dates, r['preds'], color=COLORS[name], lw=1.1,
                 alpha=0.8, label=f'{name} (테스트)', linestyle='--')

    for name, preds in future_preds.items():
        ax1.plot(future_dates, preds, color=FUT_COLORS[name], lw=2.0,
                 label=f'{name} ({PREDICT_DAYS}일 예측)', linestyle='-', marker='o', markersize=2)

    ax1.axvline(x=df.index[split], color='#f0883e', lw=1.5, linestyle=':', alpha=0.9, label='Train/Test')
    ax1.axvline(x=df.index[-1],    color='#bc8cff', lw=1.5, linestyle=':', alpha=0.9, label='예측 시작')
    ax1.axhline(y=last_price, color='#e6edf3', lw=0.8, linestyle=':', alpha=0.3)

    ax1.set_title('주가 예측 비교 (2024~2026 + 향후 30일)', fontsize=14, pad=10)
    ax1.set_ylabel('주가 (KRW)', fontsize=11)
    ax1.legend(loc='upper left', fontsize=8, framealpha=0.3, ncol=2)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:,.0f}'))
    ax1.grid(True, alpha=0.3)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))

    # ── 차트 2: Bollinger Bands ──────────────────────────────────────────────
    ax2 = fig.add_subplot(4, 1, 2)
    ax2.plot(df.index, close.values,           color='#e6edf3', lw=1.5, label='종가')
    ax2.plot(df.index, df['BB_upper'].values,  color='#f78166', lw=1.0, linestyle='--', alpha=0.8, label='BB Upper')
    ax2.plot(df.index, df['MA20'].values,      color='#8b949e', lw=1.0, linestyle='--', alpha=0.8, label='MA20')
    ax2.plot(df.index, df['BB_lower'].values,  color='#58a6ff', lw=1.0, linestyle='--', alpha=0.8, label='BB Lower')
    ax2.fill_between(df.index, df['BB_upper'].values, df['BB_lower'].values, alpha=0.07, color='#8b949e')
    ax2.plot(df.index, df['MA5'].values,  color='#ffa657', lw=1.0, label='MA5')
    ax2.plot(df.index, df['MA60'].values, color='#bc8cff', lw=1.3, label='MA60')
    ax2.set_title('Bollinger Bands & Moving Averages', fontsize=14, pad=10)
    ax2.set_ylabel('주가 (KRW)', fontsize=11)
    ax2.legend(loc='upper left', fontsize=8, framealpha=0.3)
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:,.0f}'))
    ax2.grid(True, alpha=0.3)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))

    # ── 차트 3: RSI ──────────────────────────────────────────────────────────
    ax3 = fig.add_subplot(4, 2, 5)
    rsi = df['RSI'].values
    ax3.plot(df.index, rsi, color='#d2a8ff', lw=1.5, label='RSI(14)')
    ax3.axhline(70, color='#f78166', lw=1.0, linestyle='--', alpha=0.8, label='과매수(70)')
    ax3.axhline(30, color='#3fb950', lw=1.0, linestyle='--', alpha=0.8, label='과매도(30)')
    ax3.fill_between(df.index, 70, rsi, where=(rsi > 70), color='#f78166', alpha=0.18)
    ax3.fill_between(df.index, 30, rsi, where=(rsi < 30), color='#3fb950', alpha=0.18)
    ax3.set_ylim(0, 100)
    ax3.set_title('RSI (14)', fontsize=13, pad=8)
    ax3.legend(fontsize=8, framealpha=0.3)
    ax3.grid(True, alpha=0.3)
    ax3.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))

    # ── 차트 4: MACD ─────────────────────────────────────────────────────────
    ax4 = fig.add_subplot(4, 2, 6)
    macd_v  = df['MACD'].values
    sig_v   = df['MACD_signal'].values
    hist_v  = df['MACD_hist'].values
    ax4.plot(df.index, macd_v, color='#58a6ff', lw=1.5, label='MACD')
    ax4.plot(df.index, sig_v,  color='#f78166', lw=1.2, label='Signal')
    ax4.bar(df.index, hist_v,
            color=np.where(hist_v >= 0, '#3fb950', '#f78166'), alpha=0.6, width=1)
    ax4.axhline(0, color='#8b949e', lw=0.8)
    ax4.set_title('MACD', fontsize=13, pad=8)
    ax4.legend(fontsize=8, framealpha=0.3)
    ax4.grid(True, alpha=0.3)
    ax4.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))

    # ── 차트 5: 모델 성능 바 차트 ────────────────────────────────────────────
    ax5 = fig.add_subplot(4, 2, 7)
    names   = list(results.keys())
    short   = ['LinReg', 'RF', 'GB']
    x       = np.arange(2)
    w       = 0.25
    for i, (name, sn) in enumerate(zip(names, short)):
        vals = [results[name]['MAE'] / 1000, results[name]['MAPE']]
        ax5.bar(x + i * w, vals, w, label=sn, color=list(COLORS.values())[i], alpha=0.85)
    ax5.set_xticks(x + w)
    ax5.set_xticklabels(['MAE (천원)', 'MAPE (%)'], fontsize=10)
    ax5.set_title('모델 성능 비교 (1일 예측 기준)', fontsize=13, pad=8)
    ax5.legend(fontsize=9, framealpha=0.3)
    ax5.grid(True, alpha=0.3, axis='y')

    # ── 차트 6: 예측 요약 테이블 ─────────────────────────────────────────────
    ax6 = fig.add_subplot(4, 2, 8)
    ax6.axis('off')

    bp          = future_preds[best_name]
    rsi_last    = float(df['RSI'].iloc[-1])
    macd_last   = float(df['MACD'].iloc[-1])
    macd_sig    = float(df['MACD_signal'].iloc[-1])
    rsi_txt     = '과매수' if rsi_last > 70 else ('과매도' if rsi_last < 30 else '중립')
    macd_txt    = '매수' if macd_last > macd_sig else '매도'

    rows = [
        ['현재가',       f'{last_price:,.0f} KRW',  '2026-05-31'],
        ['+7일 예측',    f'{bp[6]:,.0f} KRW',       f'{(bp[6]/last_price-1)*100:+.2f}%'],
        ['+15일 예측',   f'{bp[14]:,.0f} KRW',      f'{(bp[14]/last_price-1)*100:+.2f}%'],
        ['+30일 예측',   f'{bp[29]:,.0f} KRW',      f'{(bp[29]/last_price-1)*100:+.2f}%'],
        ['최우수 모델',  best_name,                  ''],
        ['R² (1일)',     f'{results[best_name]["R2"]:.4f}', ''],
        ['MAPE (1일)',   f'{results[best_name]["MAPE"]:.2f}%', ''],
        ['RSI(14)',      f'{rsi_last:.1f}',          rsi_txt],
        ['MACD 신호',    f'{macd_last:+,.0f}',       macd_txt],
    ]

    tbl = ax6.table(cellText=rows, colLabels=['항목', '값', '비고'],
                    cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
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
            v = rows[r - 1][2]
            if v.startswith('+'):
                cell.set_text_props(color='#3fb950')
            elif v.startswith('-'):
                cell.set_text_props(color='#f78166')

    ax6.set_title(f'예측 요약 ({best_name})', fontsize=13, pad=8)

    plt.tight_layout(rect=[0, 0, 1, 0.97])
    out = '/home/user/skills/samsung-stock-prediction/samsung_prediction.png'
    plt.savefig(out, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return out


# ── 6. 콘솔 요약 ─────────────────────────────────────────────────────────────
def print_summary(df, results, future_preds, best_name):
    close      = df['Close']
    last_price = float(close.iloc[-1])
    rsi_last   = float(df['RSI'].iloc[-1])
    macd_l     = float(df['MACD'].iloc[-1])
    macd_s     = float(df['MACD_signal'].iloc[-1])

    print("\n" + "=" * 65)
    print("  삼성전자(005930.KS) 주가 예측  [현재가: 318,500원, 2026-05-31]")
    print("=" * 65)
    print(f"\n  시뮬레이션 마지막 종가: {last_price:,.0f} KRW")
    print(f"  RSI(14): {rsi_last:.1f}  ({'과매수' if rsi_last > 70 else '과매도' if rsi_last < 30 else '중립'})")
    print(f"  MACD:    {'매수' if macd_l > macd_s else '매도'} 신호")

    print("\n  [모델 성능 (테스트셋, 1일 예측 기준)]")
    print(f"  {'모델':25s}  {'MAE':>10s}  {'RMSE':>10s}  {'R²':>7s}  {'MAPE':>7s}")
    print("  " + "-" * 67)
    for name, r in results.items():
        mark = " ★" if name == best_name else "  "
        print(f"  {name+mark:25s}  {r['MAE']:>10,.0f}  {r['RMSE']:>10,.0f}"
              f"  {r['R2']:>7.4f}  {r['MAPE']:>6.2f}%")

    print(f"\n  [향후 {PREDICT_DAYS}일 예측 - {best_name} ★]")
    bp = future_preds[best_name]
    for day in [1, 3, 5, 7, 10, 15, 20, 30]:
        p    = bp[day - 1]
        diff = (p / last_price - 1) * 100
        sign = "▲" if diff >= 0 else "▼"
        bar  = "#" * min(int(abs(diff) * 2), 40)
        print(f"  +{day:2d}일  {p:>10,.0f} KRW  {sign} {abs(diff):.2f}%  {bar}")

    print("\n  ※ 경고: 교육/참고 목적 예측입니다. 투자 결정에 사용하지 마세요.")
    print("=" * 65)


# ── Main ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df                                     = generate_data()
    df                                     = add_features(df)
    results, split, y_te, te_dates, X_sc, scaler, close_v = train_evaluate(df)
    future_preds, best                     = forecast_future(results, X_sc, close_v)
    out_path                               = plot_results(df, results, future_preds, best, split, y_te, te_dates)
    print_summary(df, results, future_preds, best)
    print(f"\n[5/5] 차트 저장 완료: {out_path}")
