# VPP/신재생에너지 에이전트 메모리 적용 가이드

## 목차
1. VPP 운영에 Agent Memory가 필요한 이유
2. 3-Agent Memory 패턴의 VPP 적용
3. IngestAgent: 에너지 데이터 수집 설계
4. ConsolidateAgent: 운영 인사이트 통합
5. QueryAgent: 운영자 지원 질의응답
6. 아키텍처 통합: PowerFabric + Agent Memory
7. 구현 예시 코드

---

## 1. VPP 운영에 Agent Memory가 필요한 이유

### 현재 VPP 모니터링의 한계

| 한계 | 설명 | Agent Memory 해결책 |
|------|------|-------------------|
| **이력 단절** | 알람 발생 → 조치 → 종료, 패턴 축적 안됨 | 장애 이력을 누적하여 패턴 자동 발견 |
| **교차분석 부재** | 기상-발전-장비-시장 데이터 각각 관리 | ConsolidateAgent가 교차 연결 |
| **암묵지 손실** | 운영자 경험이 개인에 종속 | 운영 노하우가 메모리로 축적 |
| **반응적 운영** | 장애 발생 후 대응 | 패턴 기반 사전 경고 |

### 기대 효과

- **장애 예방**: "Huawei 인버터 #3 → 외기온 35°C 이상 + 12시~15시 → 과열 효율저하" 패턴 자동 학습
- **최적 운영**: "SMP 고가 시간대 + ESS SOC 80% 이상 → 즉시 방전 권고" 패턴 축적
- **보고서 자동화**: 기억된 패턴을 기반으로 주간/월간 인사이트 자동 생성
- **인수인계 간소화**: 신규 운영자에게 축적된 메모리 기반 가이드 제공

---

## 2. 3-Agent Memory 패턴의 VPP 적용

```
┌─────────────────────────────────────────────────────┐
│              VPP Memory Orchestrator                 │
├──────────┬──────────────────┬───────────────────────┤
│          │                  │                       │
▼          ▼                  ▼                       │
┌────────┐ ┌────────────────┐ ┌──────────────────┐    │
│ Ingest │ │  Consolidate   │ │     Query        │    │
│ Agent  │ │    Agent       │ │     Agent        │    │
├────────┤ ├────────────────┤ ├──────────────────┤    │
│RTU 데이터│ │장애패턴 발견   │ │"이번 주 이슈?"  │    │
│SMP 가격 │ │SMP-발전 상관  │ │"ESS 최적화 방안?"│    │
│기상 데이터│ │ESS 전략 도출  │ │"인버터 #3 이력?" │    │
│알람 로그 │ │계절별 인사이트 │ │출처 기반 응답    │    │
└────┬───┘ └──────┬─────────┘ └────────┬─────────┘    │
     │            │                    │              │
     ▼            ▼                    ▼              │
┌─────────────────────────────────────────────────────┤
│          VPP Memory Store (SQLite/PostgreSQL)       │
│  memories: 장비이벤트, 시장데이터, 기상, 운영노트    │
│  consolidations: 교차분석 인사이트, 패턴, 전략       │
└─────────────────────────────────────────────────────┘
```

---

## 3. IngestAgent: 에너지 데이터 수집 설계

### 수집 대상 데이터

| 데이터 소스 | 수집 주기 | 중요도 기준 |
|-----------|----------|------------|
| RTU 통신 상태 | 실시간 (1분) | 통신 장애 시 0.9 |
| 인버터 성능 데이터 | 15분 | 효율 이상 시 0.8 |
| SMP 가격 | 15분 (실시간 시장) | 가격 급변 시 0.9 |
| 기상 데이터 (일사량, 온도) | 10분 | 급변 시 0.7 |
| ESS SOC/충방전 | 5분 | SOC < 20% or > 95% 시 0.8 |
| KPX 급전 지시 | 이벤트 기반 | 항상 0.9 |
| 알람 이벤트 | 이벤트 기반 | 심각도별 0.6~1.0 |
| 운영자 메모/노트 | 수동 | 항상 0.7 |

### 인제스트 구조화 스키마 (VPP 특화)

```json
{
  "summary": "인버터 #3 출력 15% 저하, 외기온 37°C",
  "entities": ["inverter_003", "site_sejong_01"],
  "topics": ["inverter_performance", "overheating"],
  "importance": 0.8,
  "equipment_id": "INV-HW-003",
  "site_id": "SEJONG-PV-3MW",
  "metric_type": "efficiency_drop",
  "metric_value": -15.0,
  "metric_unit": "%",
  "environmental_context": {
    "temperature": 37.0,
    "irradiance": 850.0
  },
  "timestamp": "2026-03-07T14:30:00+09:00"
}
```

---

## 4. ConsolidateAgent: 운영 인사이트 통합

### VPP 특화 통합 규칙

**통합 주기**: 1시간 (실시간 운영 특성 반영, 기본 30분보다 약간 길게)

**교차분석 대상**:

| 메모리 쌍 | 기대 인사이트 |
|----------|-------------|
| 기상 + 인버터 성능 | 온도-효율 상관관계, 과열 임계 조건 |
| SMP 가격 + ESS SOC | 최적 충방전 타이밍 패턴 |
| RTU 장애 + 기상 | 낙뢰/폭우 시 통신 장애 패턴 |
| 급전 지시 + 이행 결과 | 이행률 저하 원인 분석 |
| 예측 오차 + 기상 급변 | 예측 모델 보정 트리거 조건 |

### 인사이트 예시

```
통합 결과:
  연결 #1: Memory #45(인버터효율저하) ↔ Memory #52(외기온37도)
    → "Huawei INV-003은 외기온 35°C 이상에서 효율 10~15% 저하.
       오후 1-3시에 집중 발생. 냉각 설비 점검 또는
       출력 제한(90%) 스케줄 권고."

  연결 #2: Memory #60(SMP 150원/kWh) ↔ Memory #58(ESS SOC 90%)
    → "SMP 150원 이상 + ESS SOC 80% 이상 조건에서
       즉시 방전 시 추가 수익 약 230만원/일 추정."

  인사이트: "이번 주 핵심: 고온 지속으로 인버터 과열 리스크 높으나,
            SMP 고가 구간과 겹쳐 ESS 방전 전략이 더 중요.
            인버터 과열 관리와 ESS 수익 극대화를 동시에 추진할 것."
```

---

## 5. QueryAgent: 운영자 지원 질의응답

### 예시 질의응답

**Q**: "이번 주 인버터 #3 이력 요약해줘"
**A**: "이번 주 인버터 #3(Huawei, SEJONG-PV-3MW):
- 화요일 14:20 효율 저하 15% (외기온 37°C) [Memory #45]
- 수요일 13:45 효율 저하 12% (외기온 36°C) [Memory #51]
- 패턴 분석: 외기온 35°C 이상, 12~15시에 반복 발생 [Consolidation #8]
- 권고: 냉각팬 점검 또는 해당 시간대 출력 90% 제한 스케줄 적용"

**Q**: "다음 주 ESS 운영 전략은?"
**A**: "기상 예보 기반 + 축적 패턴 기반 전략:
1. SMP 고가 시간대(10~16시) ESS 방전 우선 [Memory #60, #63]
2. 야간 SMP 저가(02~06시) 충전 [기존 패턴]
3. 수요일 강우 예보 → 발전량 감소 대비 ESS 방전량 20% 축소
4. 예상 추가 수익: ~1,100만원/주 [Consolidation #12]"

---

## 6. 아키텍처 통합: PowerFabric + Agent Memory

```
PowerFabric VPP 플랫폼
┌─────────────────────────────────────────────────┐
│  기존 시스템 레이어                               │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐           │
│  │ SCADA│ │ RTU  │ │ KPX  │ │기상DB│           │
│  │Gateway│ │통신  │ │연계  │ │연동  │           │
│  └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘           │
│     │        │        │        │                │
│     ▼        ▼        ▼        ▼                │
│  ┌──────────────────────────────────────┐       │
│  │      Event Bus / Message Queue       │       │
│  │      (Kafka / RabbitMQ / Redis)      │       │
│  └──────────────┬───────────────────────┘       │
│                 │                                │
│  ═══════════════╪════════════════════════════    │
│  Agent Memory   │  Layer (신규 추가)             │
│  ═══════════════╪════════════════════════════    │
│                 ▼                                │
│  ┌──────────────────────────────────────┐       │
│  │         Memory Orchestrator          │       │
│  ├──────────┬───────────┬───────────────┤       │
│  │ Ingest   │Consolidate│    Query      │       │
│  │ Agent    │  Agent    │    Agent      │       │
│  └──────────┴───────────┴───────────────┘       │
│                 │                                │
│                 ▼                                │
│  ┌──────────────────────────────────────┐       │
│  │   Memory Store (PostgreSQL/SQLite)   │       │
│  └──────────────────────────────────────┘       │
│                 │                                │
│  ═══════════════╪════════════════════════════    │
│  활용 레이어     ▼                               │
│  ┌──────────┐ ┌──────────┐ ┌──────────────┐    │
│  │운영 대시 │ │자동 보고서│ │예측보정 피드백│    │
│  │보드 AI   │ │생성      │ │루프          │    │
│  └──────────┘ └──────────┘ └──────────────┘    │
└─────────────────────────────────────────────────┘
```

### 통합 포인트

| 기존 시스템 | 연결 방식 | Agent Memory 활용 |
|-----------|----------|-----------------|
| SCADA/RTU | Event Bus → IngestAgent | 장비 상태를 메모리로 축적 |
| KPX 급전 지시 | Webhook → IngestAgent | 급전 이행 이력 패턴 분석 |
| SMP API | 15분 폴링 → IngestAgent | 가격 패턴 기반 ESS 전략 |
| 기상 API | 10분 폴링 → IngestAgent | 기상-발전-장비 교차분석 |
| 운영 대시보드 | QueryAgent API 호출 | AI 기반 운영 Q&A |
| 보고서 시스템 | QueryAgent + 템플릿 | 인사이트 기반 자동 보고서 |

---

## 7. 구현 예시 코드

### VPP IngestAgent (이벤트 버스 소비자)

```python
import json
import asyncio
from datetime import datetime

async def consume_vpp_events(event_bus, ingest_agent):
    """Event Bus에서 VPP 이벤트를 소비하여 메모리화"""
    async for event in event_bus.subscribe("vpp.events.*"):
        # 이벤트 유형별 중요도 자동 산정
        importance = calculate_importance(event)

        memory_input = {
            "text": json.dumps(event.data, ensure_ascii=False),
            "source": f"{event.topic}/{event.equipment_id}",
            "metadata": {
                "event_type": event.type,
                "equipment_id": event.equipment_id,
                "site_id": event.site_id,
                "importance": importance,
                "timestamp": datetime.now().isoformat()
            }
        }
        await ingest_agent.process(memory_input)

def calculate_importance(event):
    """이벤트 유형별 중요도 산정"""
    importance_map = {
        "communication_failure": 0.9,
        "kpx_dispatch": 0.9,
        "inverter_alarm": 0.8,
        "efficiency_drop": 0.8,
        "smp_spike": 0.8,
        "ess_soc_critical": 0.8,
        "weather_alert": 0.7,
        "routine_data": 0.3,
    }
    return importance_map.get(event.type, 0.5)
```

### VPP QueryAgent (운영 대시보드 연동)

```python
from aiohttp import web

async def handle_operator_query(request):
    """운영자 질의 처리 API"""
    data = await request.json()
    query = data.get("query", "")
    site_filter = data.get("site_id", None)

    # 사이트 필터가 있으면 메모리 범위 제한
    context = {}
    if site_filter:
        context["filter"] = f"site_id={site_filter}"

    answer = await query_agent.process(query, context=context)

    return web.json_response({
        "answer": answer["response"],
        "sources": answer["cited_memories"],
        "confidence": answer["confidence"]
    })
```
