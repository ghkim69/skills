---
name: ai-agent-memory
description: >
  AI 에이전트 메모리 시스템 설계 및 구현 전문 스킬. Always-On Memory Agent 패턴, Vertex AI Memory Bank,
  LLM 기반 동적 메모리(Ingest-Consolidate-Query) 아키텍처, 메모리 추출/통합/검색 파이프라인 설계,
  SQLite/Vector DB 없는 경량 메모리, 멀티모달 인제스트, 비동기 메모리 생성, Scope 기반 격리,
  에이전트 간 메모리 공유 패턴을 다룬다.

  사용 시점: (1) AI 에이전트에 장기 메모리를 추가하고 싶을 때,
  (2) "에이전트 메모리 아키텍처 설계해줘"와 같은 요청,
  (3) Always-On Memory Agent 패턴 적용 또는 커스터마이징,
  (4) Vertex AI Memory Bank 통합 설계,
  (5) 메모리 추출(Extraction)/통합(Consolidation)/검색(Retrieval) 파이프라인 구현,
  (6) VPP/IoT/모니터링 시스템에 에이전트 메모리 레이어 추가,
  (7) 기존 RAG 시스템을 동적 메모리로 전환하거나 보완할 때,
  (8) 에이전트 메모리 관련 기술 비교(Vector DB vs LLM Memory vs Knowledge Graph),
  (9) Google ADK MemoryBankService 또는 PreloadMemoryTool 사용법,
  (10) 메모리 TTL, 리비전, IAM 기반 접근제어 설계.
  에이전트 메모리, 장기 기억, 세션 연속성, 개인화 관련 질문이면 이 스킬을 반드시 사용할 것.
---

# AI Agent Memory 시스템 설계 가이드

## 개요

이 스킬은 AI 에이전트에 **영속적이고 진화하는 메모리 시스템**을 설계·구현하기 위한 전문 지식을 제공한다.
기존 RAG(Retrieval-Augmented Generation)의 정적 한계를 넘어, LLM이 직접 정보를 읽고-생각하고-쓰는
**동적 메모리 패턴**을 중심으로 다룬다.

**핵심 철학**: 인간 뇌의 수면 중 기억 통합(Memory Consolidation) 메커니즘을 모방.
단순 저장이 아니라 **능동적으로 연결하고, 압축하고, 인사이트를 생성**하는 메모리.

---

## 메모리 접근법 비교

| 접근법 | 장점 | 한계 | 적합 시나리오 |
|--------|------|------|--------------|
| **Vector DB + RAG** | 대규모 문서 검색, 성숙한 생태계 | 수동적(한번 임베딩 후 검색만), 교차참조 불가 | 정적 지식베이스, FAQ |
| **대화 요약** | 구현 간단 | 시간 지남에 따라 디테일 손실, 교차참조 불가 | 단일 세션 컨텍스트 유지 |
| **Knowledge Graph** | 명시적 관계 표현 | 구축/유지 비용 높음 | 구조화된 도메인 지식 |
| **LLM Dynamic Memory** | 능동적 통합, 교차 인사이트, 진화 | LLM 비용, 환각 위험 | 개인화, 장기 에이전트, VPP 운영 |
| **Hybrid (추천)** | 각 접근법의 장점 결합 | 복잡도 증가 | 프로덕션 시스템 |

---

## 핵심 아키텍처: 3-Agent Memory Pattern

Always-On Memory Agent의 핵심은 **3개 전문 에이전트**가 역할을 분담하는 구조이다.

```
┌─────────────────────────────────────────────────┐
│                  Orchestrator                    │
│         (요청 라우팅 + 스케줄링)                  │
├──────────┬──────────────┬───────────────────────┤
│          │              │                       │
▼          ▼              ▼                       │
┌────────┐ ┌────────────┐ ┌──────────┐            │
│ Ingest │ │Consolidate │ │  Query   │            │
│ Agent  │ │   Agent    │ │  Agent   │            │
├────────┤ ├────────────┤ ├──────────┤            │
│멀티모달│ │주기적 통합 │ │전체 메모리│            │
│정보추출│ │교차참조    │ │+인사이트 │            │
│구조화  │ │인사이트생성│ │합성 응답 │            │
│저장    │ │압축        │ │출처 인용 │            │
└───┬────┘ └─────┬──────┘ └────┬─────┘            │
    │            │             │                  │
    ▼            ▼             ▼                  │
┌─────────────────────────────────────────────────┤
│              Memory Store (SQLite)              │
│  memories 테이블 + consolidations 테이블         │
└─────────────────────────────────────────────────┘
```

### Agent 1: IngestAgent — 정보 수집 및 구조화

**역할**: 멀티모달 입력(텍스트, 이미지, 오디오, 비디오, PDF 등 27종)을 받아 구조화된 메모리로 변환

**출력 스키마**:
```json
{
  "summary": "핵심 내용 2-3문장 요약",
  "entities": ["Entity1", "Entity2"],
  "topics": ["Topic1", "Topic2"],
  "importance": 0.8,
  "source": "파일명 또는 입력 경로",
  "timestamp": "ISO-8601"
}
```

**설계 원칙**:
- 중요도(importance) 0.0~1.0 스코어링으로 우선순위 관리
- Entity/Topic 자동 추출로 교차참조 가능성 확보
- 원본 소스 추적성(traceability) 보장

**인제스트 경로 (3가지)**:
1. **File Watcher**: `./inbox/` 폴더 감시 → 자동 수집 (5~10초 이내)
2. **HTTP API**: `POST /ingest` → 프로그래밍 방식 투입
3. **Dashboard UI**: Streamlit 업로드 버튼

### Agent 2: ConsolidateAgent — 기억 통합

**역할**: 주기적으로(기본 30분) 미통합 메모리를 검토하여 교차 연결 및 인사이트 생성

**처리 로직**:
```
1. 미통합(unconsolidated) 메모리 목록 조회
2. 각 메모리 쌍의 연결 가능성 평가
3. 교차 연결(Cross-reference) 생성
4. 상위 인사이트(Meta-insight) 도출
5. 관련 메모리 압축 (중복 제거, 정보 병합)
6. 통합 결과를 consolidations 테이블에 저장
7. 처리된 메모리를 consolidated=True로 마킹
```

**핵심 개념 — "수면 중 기억 통합"**:
- 인간 뇌: 수면 REM 단계에서 낮 동안의 경험을 재생(replay), 연결, 압축
- ConsolidateAgent: 백그라운드에서 동일한 패턴 수행
- 결과: 개별 메모리의 합보다 더 큰 인사이트 생성

### Agent 3: QueryAgent — 지능형 검색

**역할**: 자연어 질의에 대해 전체 메모리 + 통합 인사이트를 참조하여 합성 응답 생성

**응답 구조**:
```
Q: "다음 분기 우선순위는?"

A: "메모리 분석 기반 우선순위:
   1. API 출시 3/15 [Memory #2]
   2. 에이전트 신뢰성 갭 [Memory #1] →
      재구성적 메모리 접근법으로 해결 가능 [Memory #3]
   3. 스마트 인박스 컨셉 [Memory #4] →
      영속적 AI 메모리 시장 수요 검증"
```

---

## 기술 스택 및 저장소 설계

### SQLite 기반 경량 메모리 (Vector DB 불필요)

**설계 이유**: LLM이 직접 전체 메모리를 읽고 판단하므로 임베딩/유사도 검색 불필요

**테이블 구조**:
```sql
-- 개별 메모리
CREATE TABLE memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    summary TEXT,
    entities TEXT,          -- JSON array
    topics TEXT,            -- JSON array
    importance REAL DEFAULT 0.5,
    source TEXT,
    consolidated BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 통합 인사이트
CREATE TABLE consolidations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    memory_ids TEXT,        -- JSON array of related memory IDs
    connections TEXT,       -- 교차 연결 설명
    insight TEXT,           -- 도출된 인사이트
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 메모리 스케일링 전략

| 메모리 수 | 전략 | 비고 |
|----------|------|------|
| < 100 | 전체 로드 | QueryAgent가 모든 메모리 직접 참조 |
| 100~1,000 | importance 기반 필터링 | 상위 N개 + 최근 M개 로드 |
| 1,000~10,000 | 토픽 기반 사전 필터 + LLM | 질의 토픽 매칭 후 관련 메모리만 로드 |
| 10,000+ | Hybrid (Vector DB + LLM) | 임베딩 유사도로 후보군 선별 → LLM 통합 |

---

## Vertex AI Memory Bank 통합

Google Cloud의 관리형 메모리 서비스를 활용할 때의 아키텍처:

### 핵심 개념

**Memory Bank**는 에이전트 대화에서 장기 기억을 동적으로 생성하는 관리형 서비스:
- **Memory Extraction**: 대화에서 의미 있는 정보만 자동 추출
- **Memory Consolidation**: 새 정보를 기존 메모리와 통합 (모순 해결, 중복 제거)
- **Asynchronous Generation**: 메모리 생성을 백그라운드에서 비동기 처리
- **Scope-based Isolation**: user_id + app_name 기반 메모리 격리
- **TTL (Time-to-Live)**: 자동 만료로 오래된 메모리 정리
- **Memory Revisions**: 메모리 변화 이력 자동 추적
- **Similarity Search**: 임베딩 기반 관련 메모리 검색

### ADK 통합 패턴

```python
from google.adk.memory import VertexAiMemoryBankService
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.adk.agents import Agent

# 메모리 서비스 초기화
memory_service = VertexAiMemoryBankService(
    agent_engine_id="projects/.../reasoningEngines/..."
)

# 세션 종료 시 메모리 자동 저장 콜백
async def auto_save_session_to_memory_callback(callback_context):
    await memory_service.add_session_to_memory(callback_context.session)

# 에이전트 정의
agent = Agent(
    model="gemini-2.0-flash",
    name="memory_agent",
    instruction="사용자의 선호도와 이력을 기억하여 개인화된 응답을 제공합니다.",
    tools=[
        PreloadMemoryTool(),  # 세션 시작 시 기존 메모리 자동 로드
    ],
    after_agent_callback=auto_save_session_to_memory_callback,
)
```

### Memory Bank API 엔드포인트

| 작업 | 메서드 | 설명 |
|------|--------|------|
| GenerateMemories | POST | 대화 이력에서 메모리 자동 생성 (비동기) |
| CreateMemory | POST | 직접 메모리 삽입 (memory-as-a-tool) |
| RetrieveMemories | GET | Scope 기반 메모리 검색 (전체 또는 유사도) |
| ListMemories | GET | 특정 Scope의 모든 메모리 조회 |

---

## 도메인별 적용 패턴

### 패턴 1: VPP/에너지 모니터링 에이전트 메모리

```
IngestAgent 입력:
  - RTU 통신 장애 이벤트 로그
  - 인버터 성능 데이터 (15분 단위)
  - SMP 가격 변동 데이터
  - 기상 데이터 (일사량, 온도)

ConsolidateAgent 통합:
  - "오후 2-4시 고일사량 구간에서 Huawei 인버터 #3의
     효율이 3% 저하 → 과열 패턴과 상관"
  - "RTU 통신 장애가 3일간 2회 발생 → LTE 모뎀 안테나
     RSSI -85dBm 이하로 교체 필요"

QueryAgent 활용:
  Q: "이번 주 주요 이슈는?"
  A: "1. 인버터 #3 과열 효율저하 [Memory #12, #15]
      2. RTU 통신 불안정 - 모뎀 교체 권고 [Memory #8, #11]
      3. SMP 상승세 지속 - ESS 방전 타이밍 최적화 권고 [Memory #20]"
```

### 패턴 2: 비즈니스 보고서 자동화 에이전트 메모리

```
IngestAgent 입력:
  - 주간/월간 실적 Excel
  - 경영진 회의록 PDF
  - 시장 분석 뉴스 클리핑

ConsolidateAgent 통합:
  - "3개월 연속 온라인 채널 매출 +15% →
     오프라인 대비 마진 3%p 높음 → 투자 확대 근거"
  - "경쟁사 A의 가격 인하와 자사 B2B 계약 감소
     시기가 일치 → 인과관계 검증 필요"

QueryAgent 활용:
  Q: "다음 분기 보고서 핵심 포인트는?"
  A: "3개 핵심 포인트 도출:
      1. 온라인 채널 투자 확대 정당성 [Memory #5, #8, #12]
      2. B2B 계약 감소 원인 분석 필요 [Memory #3, #14]
      3. 원가 절감 15억 달성 → 연간 목표 초과 진행 [Memory #7]"
```

### 패턴 3: R&D 제안서/기술문서 작성 에이전트 메모리

```
IngestAgent 입력:
  - 과거 제안서 (성공/실패 모두)
  - 심사위원 피드백
  - 기술 트렌드 논문
  - 규격/표준 문서

ConsolidateAgent 통합:
  - "심사위원 피드백 패턴: '시장성 근거 부족'이 3건 중
     2건에서 지적 → 시장 규모 데이터를 Section 2에 배치"
  - "성공 제안서의 공통점: 구체적 마일스톤 + 정량 KPI +
     1페이지 인포그래픽 요약"
```

---

## HTTP API 레퍼런스

Always-On Memory Agent의 HTTP 엔드포인트:

| Endpoint | Method | 설명 |
|----------|--------|------|
| `/status` | GET | 메모리 통계 (총 수, 미통합 수) |
| `/memories` | GET | 전체 메모리 목록 |
| `/ingest` | POST | 텍스트 인제스트 `{"text": "...", "source": "..."}` |
| `/query?q=...` | GET | 자연어 질의 |
| `/consolidate` | POST | 수동 통합 트리거 |
| `/delete` | POST | 메모리 삭제 `{"memory_id": 1}` |
| `/clear` | POST | 전체 리셋 |

---

## CLI 옵션

```bash
python agent.py [options]
  --watch DIR              감시 폴더 (기본: ./inbox)
  --port PORT              HTTP API 포트 (기본: 8888)
  --consolidate-every MIN  통합 주기 (기본: 30분)
```

---

## 설계 체크리스트

새로운 에이전트 메모리 시스템을 설계할 때 확인할 항목:

### 아키텍처 결정
- [ ] 메모리 저장소 선택 (SQLite / PostgreSQL / Vertex AI Memory Bank)
- [ ] 예상 메모리 규모 산정 → 스케일링 전략 결정
- [ ] 인제스트 경로 정의 (파일감시 / API / UI / 자동)
- [ ] 통합 주기 설정 (실시간 / 주기적 / 이벤트 트리거)
- [ ] Scope 설계 (user_id / app_name / tenant_id)

### 메모리 품질
- [ ] 중요도 스코어링 기준 정의
- [ ] Entity/Topic 추출 프롬프트 튜닝
- [ ] 통합 시 모순 해결(Contradiction Resolution) 정책
- [ ] TTL 정책 (만료 기간, 갱신 조건)
- [ ] 메모리 리비전 추적 필요 여부

### 운영
- [ ] 모니터링: 메모리 수, 통합 성공률, 질의 응답시간
- [ ] 비용: LLM 호출 횟수 × 단가 (Flash-Lite 권장: 저비용 24/7)
- [ ] 보안: Scope 기반 격리, IAM 조건부 접근
- [ ] 백업: SQLite → S3/GCS 주기적 백업 or 관리형 서비스

---

## LLM 모델 선택 가이드

| 용도 | 권장 모델 | 이유 |
|------|----------|------|
| IngestAgent (24/7 백그라운드) | Gemini Flash-Lite | 빠르고 저렴, 구조화 추출에 충분 |
| ConsolidateAgent (주기적) | Gemini Flash | 교차참조에 더 높은 추론력 필요 |
| QueryAgent (사용자 대면) | Gemini Pro / Claude | 합성 응답 품질이 UX 결정 |
| Memory Bank (관리형) | 서비스 내장 모델 | Google 인프라에서 자동 처리 |

---

## 참조 문서

상세 구현 가이드가 필요할 때 아래 문서를 참조:

- `references/always-on-memory-patterns.md`: 3-Agent 패턴 상세 구현, 프롬프트 템플릿
- `references/vertex-ai-memory-bank.md`: Vertex AI Memory Bank 설정, ADK 통합, 거버넌스
- `references/memory-scaling-strategies.md`: 규모별 스케일링 전략, Hybrid 아키텍처

## 스크립트

- `scripts/memory_schema_generator.py`: SQLite 메모리 스키마 자동 생성
- `scripts/consolidation_analyzer.py`: 통합 품질 분석 (연결 밀도, 인사이트 커버리지)
