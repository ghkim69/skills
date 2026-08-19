---
name: renewable-energy-trading
description: "신재생에너지 전력거래 통합관리 전문 지식. VPP 및 관제 플랫폼 개발, 전력거래 데이터 분석, RPS 의무공급량 계산, SMP/REC 수익 분석, 인버터 및 RTU 프로토콜 제어, 실시간 시장(15분 단위) 및 이중정산 체계, 예측 오차율 관리, 임밸런스 페널티 계산, 급전 지시 처리, ESS 최적 운영, 전력시장 규정 및 기술 표준 참조, VPP Agent Memory 아키텍처 설계. 사용 시점: (1) RPS 의무공급량 계산 방법 질문, (2) SMP 가격 분석 또는 수익 계산, (3) RTU 통신 오류 조치 절차, (4) 인버터 프로토콜 및 출력 제어 방법, (5) VPP 자원 통합 운영 전략, (6) 예측 오차율 및 인센티브/페널티 계산, (7) 모니터링 알람 기준 설정, (8) 전력거래 보고서 작성, (9) 전력시장 운영규칙 또는 기술 표준 참조, (10) 분산에너지 특별법 또는 이중정산 구조 관련 질문, (11) VPP/에너지 시스템에 AI 에이전트 메모리 레이어를 추가하거나 설계할 때, (12) PowerFabric에 장비 이력 패턴 분석, SMP-ESS 전략 자동화, 운영 인사이트 축적 기능을 추가할 때"
---

# 신재생에너지 전력거래 통합관리

## 개요

이 스킬은 신재생에너지 전력거래 및 VPP(가상발전소) 통합관리에 필요한 전문 지식을 제공합니다. 2026년 현재 진행 중인 전력시장의 대전환(하루전 시장 → 실시간 시장, 15분 단위 정산, 이중정산 체계)을 반영하여, 시스템 개발부터 현장 운영까지 실무에 바로 적용할 수 있는 정보를 담고 있습니다.

**주요 기능**:
- 전력거래 규정 및 정산 로직
- VPP 자원 통합 운영 전략
- RTU/인버터 프로토콜 및 제어
- 데이터 분석 및 수익 계산
- 시스템 운영 및 트러블슈팅
- **VPP Agent Memory**: 장비 이력 패턴 분석, SMP-ESS 전략 자동 도출, 운영 인사이트 축적

## 핵심 활용 영역

### 1. 규정 및 정책

전력거래와 관련된 법규, 규정, 정산 로직을 이해하고 시스템에 반영해야 할 때:

**질문 예시**:
- "RPS 의무공급량은 어떻게 계산하나요?"
- "2026년 전력시장 규정 변화가 시스템에 어떤 영향을 주나요?"
- "분산에너지 특별법의 P2P 거래 정산 로직은?"

**참조 문서**:
- `references/rps-regulations.md`: RPS 의무공급량 계산 및 REC 발급
- `references/power-market-regulations.md`: 실시간 시장, 이중정산, 예측제도
- `references/technical-standards.md`: 전력시장 운영규칙, KSGA, IEC 61850 등

### 2. 시스템 운영 및 트러블슈팅

RTU 통신 장애, 인버터 제어, VPP 자원 관리, 모니터링 알람 등 실제 운영 시:

**질문 예시**:
- "RTU 통신이 끊겼을 때 조치 절차는?"
- "Huawei 인버터의 출력 제어 명령은 어떻게 보내나요?"
- "VPP에서 ESS 충방전을 최적화하는 방법은?"
- "전압 이탈 알람 임계값은 어떻게 설정하나요?"

**참조 문서**:
- `references/rtu-troubleshooting.md`: 3단계 RTU 통신 장애 대응
- `references/inverter-protocols.md`: Modbus, SunSpec, 제조사별 특이사항
- `references/vpp-operations.md`: MILP 기반 ESS 스케줄링, 급전 지시 처리
- `references/monitoring-alarms.md`: 전압/주파수/통신 알람 기준

### 3. 데이터 분석 및 수익 계산

SMP 가격 분석, 발전량 집계, 이중정산 구조 반영한 수익 계산 시:

**질문 예시**:
- "최근 한 달간 SMP 가격 추이를 분석해줘"
- "이중정산 구조에서 임밸런스 페널티는 어떻게 계산하나요?"
- "예측 오차율이 8%를 넘으면 인센티브를 못 받나요?"

**참조 문서**:
- `references/data-analysis.md`: 가중평균 SMP, 결측치 처리, 이중정산 공식

**계산 스크립트**:
- `scripts/calculate_rps_obligation.py`: RPS 의무공급량 자동 계산
- `scripts/calculate_revenue.py`: 이중정산, REC, 인센티브, 페널티 종합 계산
- `scripts/calculate_forecast_error.py`: 예측 오차율, MAE, RMSE, MAPE 평가

### 4. 보고서 작성

일간/월간 운영 보고서, KPX 제출용 보고서, 이상 상황 보고서 작성 시:

**질문 예시**:
- "월간 발전량 및 수익 보고서 작성해줘"
- "KPX 제출용 계량 데이터 양식은?"
- "예측 정확도 평가 보고서 구조는?"

**참조 문서**:
- `references/reporting-templates.md`: 일간/월간/특수 보고서 구조 및 항목

### 5. VPP Agent Memory 설계 및 운영

VPP/에너지 시스템에 AI 에이전트 메모리 레이어를 추가할 때:

**질문 예시**:
- "PowerFabric에 에이전트 메모리를 어떻게 통합하나요?"
- "장비 장애 패턴을 자동으로 학습하는 시스템을 만들고 싶어요"
- "SMP 가격과 ESS 운영의 교차 인사이트를 자동 생성하려면?"
- "VPP 운영 노하우를 AI가 축적하도록 설계하는 방법은?"

**Agent Memory 3-Agent 패턴 (VPP 적용)**:
- **IngestAgent**: RTU/인버터/SMP/기상 데이터를 구조화된 메모리로 수집
- **ConsolidateAgent**: 1시간 주기로 교차분석 (기상↔효율, SMP↔ESS, 장애↔환경)
- **QueryAgent**: 운영자 자연어 질의 → 출처 기반 답변 + 운영 권고

**참조 문서**:
- `references/vpp-agent-memory.md`: VPP Agent Memory 아키텍처, 통합 설계, 구현 코드

## 빠른 시작 가이드

### RPS 의무공급량 계산

```bash
python scripts/calculate_rps_obligation.py \
    --total 10000000 \
    --renewable 500000 \
    --year 2026
```

### 종합 수익 계산 (이중정산 구조)

```python
from scripts.calculate_revenue import calculate_total_revenue

result = calculate_total_revenue(
    q_da=100.0,           # 하루전 낙찰량 (MWh)
    smp_da=120.0,         # 하루전 SMP (원/kWh)
    q_actual=105.0,       # 실제 발전량 (MWh)
    smp_rt=125.0,         # 실시간 SMP (원/kWh)
    rec_config={
        'market_type': 'spot',
        'spot_price': 45000,
        'weight': 1.0
    },
    forecast_error_rate=0.05  # 오차율 5%
)

print(f"총 수익: {result['total_revenue']:,.0f}원")
```

### 예측 오차율 평가

```python
from scripts.calculate_forecast_error import evaluate_forecast_performance

result = evaluate_forecast_performance(
    actuals=[800, 850, 900, ...],  # 실제 발전량 (15분 단위)
    forecasts=[750, 820, 880, ...],  # 예측 발전량
    capacity=1000  # 설비 용량 (kW)
)

print(f"평균 오차율: {result['average_error_rate']:.2%}")
print(f"인센티브 수령: {result['eligible_for_incentive']}")
```

## 워크플로우: 전력거래 데이터 분석

일반적인 데이터 분석 워크플로우:

```
1. 데이터 수집 및 전처리
   ├─ 15분 단위 발전량 데이터 수집
   ├─ 결측치 처리 (선형 보간 또는 유사일 대치)
   └─ 이상치 필터링 (물리적 한계, 변동폭 제한)

2. SMP 가격 분석
   ├─ 시간대별 가중평균 SMP 계산 (발전량 가중치)
   ├─ 피크/오프피크 구분
   └─ 가격 변동성 지표 (CV, Ramp)

3. 수익 계산 (이중정산 구조)
   ├─ SMP 정산금 = (하루전 정산) + (실시간 정산)
   ├─ REC 판매수익 (현물 or 장기계약)
   ├─ 예측 인센티브 (오차율 8% 이내)
   └─ 임밸런스 페널티 차감

4. 보고서 작성
   ├─ 일간 보고서 (운영 실무자용)
   └─ 월간 보고서 (경영진용)
```

**참조**: `references/data-analysis.md`, `references/reporting-templates.md`

## 워크플로우: RTU 통신 장애 대응

통신 장애 발생 시 3단계 대응:

```
Phase 1. 원격 모니터링 (관제센터)
   ├─ 장애 범위 판단 (단독/권역/전체)
   ├─ 원격 리셋 시도
   ├─ 통신사 CMS 회선 상태 확인
   └─ KPX 통보 (24시간 이상 예상 시)

Phase 2. 현장 조치 (O&M 팀)
   ├─ 전원/LED 상태 확인
   ├─ RS-485 연결 점검 (Daisy-chain 방식)
   ├─ LTE 모뎀 안테나 RSSI 확인
   └─ ★ SD카드 데이터 백업 (필수) ★

Phase 3. 데이터 복구 및 정산 처리
   ├─ 결측 데이터 보정 (Back-filling)
   ├─ KPX 계량값 정정 신청
   └─ 재발 방지 (Retry Logic, 저장소 확대)
```

**참조**: `references/rtu-troubleshooting.md`

## 워크플로우: VPP 자원 통합 운영

15분 단위 실시간 급전 지시 처리:

```
1. KPX 급전 지시 수신
   └─ 프로토콜: XML/Web Service or DNP3.0

2. 자원 분배 알고리즘
   ├─ Merit Order (경제성 기반)
   ├─ Weighted Distribution (용량/신뢰도 가중)
   └─ Fairness (누적 제어량 고려)

3. RTU → 인버터 제어
   ├─ Modbus Write Command
   ├─ Ramp Rate 설정 (분당 10% 권장)
   └─ Feedback Loop (이행 확인)

4. 모니터링 및 보고
   ├─ 이행률 감시 (실제/지시 비율)
   ├─ Latency 관리 (1분 내 제어 시작)
   └─ KPX 이행 결과 보고
```

**참조**: `references/vpp-operations.md`, `references/inverter-protocols.md`

## 2026년 핵심 변화 요약

전력시장의 대전환기 (Legacy → To-Be):

| 항목 | 기존 | 2026년 신규 |
|------|------|------------|
| **정산 주기** | 1시간 | 15분 (데이터 4배 증가) |
| **정산 방식** | 단일 정산 | 이중 정산 (하루전 + 실시간) |
| **예측 오차** | 10~12% 허용 | 8% 이내 (강화) |
| **대상 자원** | 화석연료 | VPP, ESS, 재생에너지 |
| **가격 체계** | SMP | SMP + LMP + 용량요금 |
| **통신** | 단방향 검침 | 양방향 실시간 급전 |

**시스템 영향**:
- 실시간 처리 성능 강화 필수
- 이중 정산 로직 구현
- 예측 알고리즘 정확도 향상
- 15분 단위 급전 지시 대응

## 문제 해결 가이드

### 인버터 제어 명령이 안 먹힐 때

체크리스트 (제조사별):

**SMA**:
- [ ] 관리자 로그인 후 'Modbus TCP Server On' 설정했나요?
- [ ] 레지스터 주소 Offset (+1 or +40001) 적용했나요?

**Huawei**:
- [ ] SmartLogger와 통신하고 있나요? (인버터 직접 X)
- [ ] SmartLogger 내부 Unit ID 매핑 확인했나요?

**Sungrow**:
- [ ] 1-based vs 0-based 주소 혼동 없나요?
- [ ] 모델명별 레지스터 맵 확인했나요?

**SolarEdge**:
- [ ] SetApp으로 'SunSpec' 모드 활성화했나요?

**참조**: `references/inverter-protocols.md`

### 예측 오차율이 계속 8%를 초과할 때

점검사항:

1. **기상 데이터 품질**: 실시간 일사량계 데이터 정확한가요?
2. **모델 재보정**: 최근 30일 데이터로 모델 재학습했나요?
3. **앙상블 가중치**: Physical/Weather/AI 모델 가중치 조정했나요?
4. **ESS 보정 로직**: 오차 발생 시 ESS가 즉시 개입하나요?

**참조**: `references/vpp-operations.md` (예측 및 보정 섹션)

## 리소스 구성

### scripts/ (계산 자동화)

Python 스크립트를 통해 복잡한 계산을 자동화합니다:

- `calculate_rps_obligation.py`: RPS 의무공급량 계산
- `calculate_revenue.py`: 이중정산, REC, 인센티브, 페널티 종합 수익 계산
- `calculate_forecast_error.py`: 예측 오차율, MAE, RMSE, MAPE 평가

### references/ (참조 문서)

상세한 참조 문서를 통해 전문 지식을 제공합니다:

**규정 및 정책**:
- `rps-regulations.md`: RPS 제도 및 의무공급량
- `power-market-regulations.md`: 전력시장 대전환 (실시간 시장, 이중정산)
- `technical-standards.md`: 전력시장 운영규칙, KSGA, IEC 표준

**시스템 운영**:
- `rtu-troubleshooting.md`: RTU 통신 장애 3단계 대응
- `inverter-protocols.md`: Modbus, SunSpec, 제조사별 특이사항
- `vpp-operations.md`: ESS 최적화, 급전 지시, 자원 분배
- `monitoring-alarms.md`: 전압/주파수/통신/성능 알람 기준

**분석 및 보고**:
- `data-analysis.md`: SMP 분석, 결측치 처리, 수익 계산 공식
- `reporting-templates.md`: 일간/월간/특수 보고서 구조

**Agent Memory**:
- `vpp-agent-memory.md`: VPP Agent Memory 아키텍처, 3-Agent 패턴, PowerFabric 통합, 구현 코드

## 추가 학습 자료

각 참조 문서는 독립적으로 읽을 수 있도록 구성되어 있습니다. 필요한 주제의 문서를 직접 참조하세요:

- 처음 시작: `rps-regulations.md`, `power-market-regulations.md`
- 시스템 개발: `technical-standards.md`, `vpp-operations.md`
- 현장 운영: `rtu-troubleshooting.md`, `inverter-protocols.md`, `monitoring-alarms.md`
- 데이터 분석: `data-analysis.md`, `reporting-templates.md`
