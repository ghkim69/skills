# VPP 자원 통합 운영

2026년 **실시간 시장(15분 단위)**과 **이중정산(Two-Settlement)** 체계에 최적화된 VPP 운영 전략입니다.

## 1. ESS 충방전 스케줄링 (Optimization Logic)

단순 '저장-방전'이 아니라, **SMP 차익 거래(Arbitrage)**와 **임밸런스 페널티 회피(Balancing)** 두 가지 목적함수를 동시에 만족해야 합니다.

### 최적 운영 로직 (MILP 기반)

**알고리즘**: MILP (Mixed Integer Linear Programming)
- 15분 단위 최적 스케줄 도출

**입력 변수**:
- 익일/당일 SMP 예측값
- 재생에너지 발전 예측량
- ESS 현재 SOC
- 배터리 효율

**제약 조건 (Constraint)**:
- SOC Min/Max: 5% ~ 95%
- C-rate 제한: 충전 0.5C, 방전 1.0C
- PCS 용량 및 변환 효율: DC/AC Round-trip Efficiency 약 85~90%

**목적함수**:
```
Maximize: (SMP 차익 수익) - (임밸런스 페널티) - (배터리 열화 비용)
```

### SOC (State of Charge) 관리 전략

#### Dynamic Reserve

예측 오차 대응을 위해 **SOC의 상/하단 10~15%는 항상 '예비력(Reserve)'**으로 남겨둡니다.

```
┌─────────────────────────┐
│   95% ├─ 상단 Reserve  │ ← 과잉 발전 대비
├─────────────────────────┤
│   80% ┐                 │
│       │  차익 거래      │ ← SMP Arbitrage 활용 구간
│       │  활용 구간      │
│   20% ┘                 │
├─────────────────────────┤
│    5% ├─ 하단 Reserve  │ ← 과소 발전 대비
└─────────────────────────┘
```

#### 배터리 수명(SOH) 고려

**DOD (Depth of Discharge)** 깊을수록 수명 급격 감소
→ 수익성 낮은 구간에서는 충방전 멈추는 **Dead-band 로직** 적용

**Dead-band 기준**:
```
IF (SMP_차익 < 배터리_열화_비용):
    충방전 중지
```

## 2. 재생에너지 예측 및 보정 (Forecasting & Balancing)

예측 오차를 줄여 페널티를 최소화하는 것이 VPP 수익의 핵심입니다.

### 발전량 예측 방법 (Ensemble Model)

#### 태양광 예측

**앙상블 모델 구성**:
1. **Physical Model**: 패널 각도, 효율, 온도 계수
2. **Weather API**: 기상청/해외 기상 (일사량, 운량, 기온)
3. **AI Model**: LSTM, Transformer 등 딥러닝

**데이터 소스**:
- 기상청 API (단기예보, 초단기예보)
- AWS (Amazon Weather Service)
- 현장 일사량계 실시간 데이터

#### 풍력 예측

**핵심 변수**:
- 풍속, 풍향
- **지형적 특성(CFD)**: Computational Fluid Dynamics
- 공기 밀도 보정

**난이도**: 태양광 대비 높음
→ 최근 1~3시간 전 **단기 예측(Nowcasting) 가중치** 높임

### 예측 오차 보정 (Smoothing Logic)

**로직**:
```
IF 실시간_발전량 > 입찰량 + 허용오차:
    ESS 충전 (Charge) → 과잉 발전 흡수

IF 실시간_발전량 < 입찰량 - 허용오차:
    ESS 방전 (Discharge) → 과소 발전 보충
```

**우선순위**:
```
임밸런스 페널티 회피 > SMP 차익 거래
```
*페널티 비용이 SMP 수익보다 큰 경우가 많음*

### 오차율 허용 범위 및 페널티 (2025/2026 기준)

**허용 오차**: 발전량의 **8% 이내** (기존 10~12%에서 강화)

**정산식**:
```
페널티 = (실시간 발전량 - 급전지시량 - 허용오차) × 페널티 단가
페널티 단가 = SMP 등락폭 반영
```

**개발 포인트**:
오차율 8% 초과 예상 시 시스템이 자동으로 운영자에게 **'입찰 수정(Re-bidding)' 알람** 발송

## 3. 15분 단위 급전 지시 처리 프로세스 (Real-time Dispatch)

KPX와 VPP 플랫폼, 그리고 개별 자원 간의 긴밀한 통신 체계입니다.

### ① KPX MX 시스템 수신 (Inbound)

**프로토콜**: 전용선/VPN을 통한 XML/Web Service 또는 DNP3.0 over TCP

**수신 데이터**:
- `Target Value (MW)`: 목표 출력
- `Start Time`: 시작 시각
- `Duration`: 지속 시간
- `Type`: 비상 급전 / 경제 급전

**PM 체크**: KPX 지시는 발전소 전체(Aggregated)에 대해 내려옴
→ 개별 자원으로 쪼개는 것은 VPP 몫

### ② 자원 분배 알고리즘 (Allocation Logic)

지시받은 총 감발량(예: -10MW)을 개별 자원에 나누는 방법:

#### 방법 1: Merit Order (경제성 기반)

발전 단가가 높거나 효율이 낮은 자원부터 출력 제한

```
우선순위: 노후 태양광 > 신규 태양광 > 풍력 > ESS
```

#### 방법 2: Weighted Distribution (가중치 기반)

**설비 용량 비례**:
```
분배량 = 총 감발량 × (해당 자원 용량 / 전체 용량)
```

**통신/제어 신뢰도 가중치**:
- 응답 속도 빠르고 통신 안정적인(RTT 짧은) 자원에 우선 할당
- 실패 확률 감소

#### 방법 3: Fairness (공정성)

**누적 제어 시간/량** 관리하여 특정 발전소만 계속 제어되지 않도록 **순환 할당(Round Robin)**

**구현**:
```python
for resource in resources:
    if resource.cumulative_curtailment < threshold:
        allocate_to(resource)
```

### ③ 모니터링 및 피드백 (Closed Loop)

**이행률 (Performance Ratio) 감시**:
```
이행률 = (실제 감발량 / 지시 감발량) × 100
```

**Latency 관리**:
- KPX 지시 수신 후 **1분 이내** 현장 제어 시작
- **5~15분 내** 목표 출력 도달
- Ramp Rate 준수 필수

**피드백 루프**:
```
KPX 지시
  ↓
VPP 플랫폼 수신
  ↓
자원 분배 (Allocation)
  ↓
RTU → 인버터 제어
  ↓
실시간 모니터링 (이행률 확인)
  ↓
KPX 이행 결과 보고
```

## 4. VPP 운영 KPI

VPP 성능을 평가하는 핵심 지표입니다.

| KPI | 목표값 | 측정 방법 |
|-----|--------|-----------|
| **예측 정확도** | 오차율 8% 이내 | MAPE, RMSE |
| **급전 이행률** | 95% 이상 | 실제 감발량 / 지시 감발량 |
| **응답 시간** | 1분 이내 제어 시작 | 지시 수신 → 제어 완료 |
| **ESS 가동률** | 80% 이상 | 가동 시간 / 전체 시간 |
| **수익률** | 목표 대비 달성률 | 실제 수익 / 예상 수익 |

## 5. 시스템 아키텍처 요구사항

VPP 플랫폼 개발 시 필수 고려사항:

**실시간 처리**:
- 15분 단위 데이터 수집 및 정산
- 급전 지시 1분 내 처리

**확장성**:
- 자원 추가 시 즉시 통합 가능한 구조
- 수평 확장(Horizontal Scaling) 지원

**신뢰성**:
- 이중화(Redundancy) 구성
- Failover 메커니즘

**보안**:
- 전용선/VPN 통신
- End-to-End 암호화
- 접근 제어 (RBAC)

## 관련 스크립트 및 문서

- `scripts/calculate_revenue.py`: 이중 정산 및 임밸런스 페널티 계산
- `scripts/calculate_forecast_error.py`: 예측 오차율 및 인센티브 판정
- `references/inverter-protocols.md`: 인버터 제어 프로토콜
- `references/data-analysis.md`: SMP 가중평균 및 수익 분석
