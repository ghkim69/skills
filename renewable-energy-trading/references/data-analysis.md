# 데이터 분석 방법론

전력거래 데이터 분석 시 사용하는 계산 방법과 공식입니다.

## 1. SMP 가격 분석

### 시간대별 가중평균 SMP 계산

**단순 산술 평균은 전력거래에서 의미 없습니다.** 발전량이 많은 시간에 가격이 높아야 실제 수익이 되기 때문입니다.

**공식**:
```
가중평균 SMP = Σ(시간대별 SMP × 해당 시간 거래량) / Σ총 거래량
```

**PM Note**: 발전소별 수익 분석 시에는 '거래량' 자리에 해당 발전소의 **'발전량'**을 넣어야 **'실제 정산 단가(Effective Price)'**가 나옵니다.

**예시 (태양광)**:
```python
# 태양광은 낮 시간대 SMP에 집중 반영
effective_smp = sum(
    smp[hour] * generation[hour]
    for hour in range(24)
) / sum(generation)
```

### 피크/오프피크 구분

**시간대 구분** (일반적 기준):
- **피크 (Peak)**: 09:00 ~ 23:00 (주간)
- **오프피크 (Off-Peak)**: 23:00 ~ 09:00 (야간)

**계절별 세분화**:
- **여름 피크** (7~8월): 10:00 ~ 12:00, 13:00 ~ 17:00
- **겨울 피크** (12~2월): 10:00 ~ 12:00, 17:00 ~ 20:00

### 가격 변동성 지표 (Volatility)

#### 변동계수 (CV, Coefficient of Variation)

```
CV = 표준편차(σ) / 평균(μ)
```

**용도**: SMP나 REC 가격의 변동성 측정, 리스크 관리

**해석**:
- CV < 0.2: 안정적
- 0.2 ≤ CV < 0.5: 보통
- CV ≥ 0.5: 변동성 높음 (리스크 큼)

#### Ramp 분석

```
Ramp = P_t - P_{t-1}
```

**용도**: 전 시간대 대비 가격 변화량, ESS 충방전 알고리즘에서 급격한 가격 상승/하락 구간 탐지

## 2. 발전량 데이터 전처리 (Preprocessing)

원시 데이터(Raw Data)는 통신 불량 등으로 반드시 구멍(Missing)이나 튀는 값(Outlier)이 있습니다.

### 결측치(Missing Data) 처리

#### 단기 결측 (1~3개 구간, 15~45분)

**방법**: 선형 보간법 (Linear Interpolation)

```
y = y1 + (x - x1) × (y2 - y1) / (x2 - x1)
```

**예시**:
```python
# 12:00 = 500kW, 12:30 = 누락, 12:45 = 600kW
# 12:30 추정값 = 500 + (15/45) × (600 - 500) = 533.3kW
```

#### 장기 결측 (1시간 이상)

**방법**: 유사일 대치법 (Similar Day Imputation)

**절차**:
1. 과거 30일 중 기상 조건(맑음/흐림)이 가장 유사한 날 선택
2. 해당 날의 동시간대 패턴 복사(Copy)
3. 결측 구간에 적용

**주의**: 단순 0 처리 금지 (정산 손실)

### 이상치(Outlier) 필터링

#### 물리적 한계 필터

**조건**:
```
IF 발전량 > 설비용량 × 1.10:
    이상치로 판정 (센서 오류)
```

**조치**: 해당 값 제거 후 선형 보간

#### 변동폭 제한 (Ramp Limit)

**조건**:
```
IF |P_t - P_{t-1}| / P_{t-1} > 0.8:
    AND 인버터 로그에 이상 없음:
        이상 데이터로 마킹
```

**구분**: 구름 영향(정상) vs 센서 오류(이상)

## 3. 발전량 데이터 집계

### 15분 → 1시간 집계

```python
hourly_generation = sum(
    quarter_generation[i]
    for i in range(4)  # 15분 × 4 = 1시간
) / 4  # MWh 단위 환산
```

### 1시간 → 1일 집계

```python
daily_generation = sum(
    hourly_generation[hour]
    for hour in range(24)
)
```

### 1일 → 1월 집계

```python
monthly_generation = sum(
    daily_generation[day]
    for day in range(1, days_in_month + 1)
)
```

## 4. 수익 계산 공식 (Settlement Logic)

2026년 시스템은 **이중 정산** 로직을 반드시 포함해야 합니다.

### ① SMP 정산금 (이중 정산 구조)

**기본식**:
```
정산금 = (Q_DA × SMP_DA) + (Q_Imbalance × SMP_RT)
```

여기서:
- `Q_DA`: 하루전 시장 낙찰량 (MWh)
- `SMP_DA`: 하루전 시장 가격 (원/kWh)
- `Q_Imbalance = Q_Actual - Q_DA`: 임밸런스 수량 (MWh)
- `Q_Actual`: 실시간 발전량 (MWh)
- `SMP_RT`: 실시간 시장 가격 (원/kWh)

**PM Note**: 계획(입찰)대로 발전하면 하루전 가격으로 받고, 오차만큼은 실시간 가격으로 정산(또는 페널티)받는 구조

### ② REC 판매수익

#### 현물 시장

```
REC 수익 = REC 수량 × 체결 단가
```

**REC 수량 계산**:
```
REC 수량 = 발전량(MWh) × 가중치 ÷ 1,000
```

**주의**: 소수점 절사 기준 확인 필수

#### 장기 계약 (고정가격)

```
매출 = 발전량 × (계약단가 - SMP) + (발전량 × SMP)
     = 발전량 × 계약단가
```

**특징**: SMP 변동과 무관하게 총액 고정

### ③ 재생에너지 예측 인센티브

```
인센티브 = 발전량 × 인센티브 단가
```

**조건**: 예측 오차율 **8% 이내**일 때만 지급

**인센티브 단가**: 3~4원/kWh (정부 고시)

**오차율 계산**:
```
오차율 = |실제값 - 예측값| / 설비용량 × 100(%)
```

### ④ 임밸런스 (Imbalance) 페널티

```
페널티 = |Q_Actual - Q_DA| × 페널티 계수(α)
```

**로직**: 예측을 벗어난 발전량은 시장에 부담을 주므로, 정산금에서 차감하거나 낮은 가격으로 정산

**페널티 계수**: 일반적으로 1.2 ~ 1.5

### ⑤ 총 수익

```
총 수익 = SMP 정산금 + REC 판매수익 + 예측 인센티브 - 임밸런스 페널티
```

## 5. 성능 지표 (Performance Metrics)

### PR (Performance Ratio)

```
PR = 실제 발전량 / 이론 발전량 × 100(%)
```

**이론 발전량**: 일사량 기반 최대 발전 가능량

**목표값**: 80% 이상

### 가동률 (Availability)

```
가동률 = 가동 시간 / 일조 시간 × 100(%)
```

**목표값**: 95% 이상

### 손실 분석 (Loss Analysis)

```
총 손실 = 이론 발전량 - 실제 발전량

기상 손실 = (흐림/비 영향) → 불가항력
설비 손실 = (인버터 Trip, 고장) → 개선 필요
```

## 6. 계산 자동화

스킬에 포함된 스크립트를 사용하여 복잡한 계산을 자동화할 수 있습니다:

### RPS 의무공급량 계산

```bash
python scripts/calculate_rps_obligation.py \
    --total 10000000 \
    --renewable 500000 \
    --year 2026
```

### 종합 수익 계산

```python
from scripts.calculate_revenue import calculate_total_revenue

result = calculate_total_revenue(
    q_da=100.0,
    smp_da=120.0,
    q_actual=105.0,
    smp_rt=125.0,
    rec_config={
        'market_type': 'spot',
        'spot_price': 45000,
        'weight': 1.0
    },
    forecast_error_rate=0.05
)

print(f"총 수익: {result['total_revenue']:,.0f}원")
```

### 예측 오차율 평가

```python
from scripts.calculate_forecast_error import evaluate_forecast_performance

result = evaluate_forecast_performance(
    actuals=actual_generation_list,
    forecasts=forecast_generation_list,
    capacity=1000  # kW
)

print(f"평균 오차율: {result['average_error_rate']:.2%}")
print(f"인센티브 수령 가능: {result['eligible_for_incentive']}")
```

## 분석 체크리스트

- [ ] SMP 가중평균 계산 (발전량 가중치 적용)
- [ ] 피크/오프피크 구분 및 시간대별 분석
- [ ] 변동계수(CV) 및 Ramp 분석
- [ ] 결측치 처리 (선형 보간 or 유사일 대치)
- [ ] 이상치 필터링 (물리적 한계, 변동폭)
- [ ] 15분 → 시간 → 일 → 월 집계
- [ ] 이중 정산 구조 반영한 SMP 정산금 계산
- [ ] REC 수량 및 수익 계산 (가중치 적용)
- [ ] 예측 오차율 및 인센티브 판정
- [ ] 임밸런스 페널티 계산
- [ ] PR, 가동률, 손실 분석
