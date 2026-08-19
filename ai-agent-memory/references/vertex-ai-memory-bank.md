# Vertex AI Memory Bank 통합 가이드

## 목차
1. Memory Bank 개요 및 핵심 개념
2. 설정 및 초기화
3. ADK 통합 (VertexAiMemoryBankService)
4. 메모리 생성 (Extraction + Consolidation)
5. 메모리 검색 (Scope 기반 + 유사도)
6. 거버넌스 (TTL, 리비전, IAM)
7. 프로덕션 배포 패턴

---

## 1. Memory Bank 개요

Vertex AI Memory Bank는 에이전트 대화에서 장기 기억을 동적으로 생성하는 관리형 서비스.

### 핵심 동작 모델

```
사용자 대화 → Sessions (이벤트 저장)
                ↓
         GenerateMemories (비동기)
                ↓
         ┌──────────────┐
         │  Extraction   │ → 의미 있는 정보만 추출
         └──────┬───────┘
                ↓
         ┌──────────────┐
         │Consolidation │ → 기존 메모리와 통합 (중복 제거, 모순 해결)
         └──────┬───────┘
                ↓
         Memory Store (Scope별 격리 저장)
                ↓
         RetrieveMemories → 에이전트 프롬프트에 주입
```

### 메모리 구조

```json
{
  "name": "projects/.../memories/abc123",
  "scope": {
    "user_id": "user_001",
    "app_name": "vpp_agent"
  },
  "fact": "사용자는 Huawei 인버터 기반 3MW 태양광 발전소를 운영 중이다.",
  "create_time": "2026-03-01T09:00:00Z",
  "update_time": "2026-03-05T14:30:00Z"
}
```

---

## 2. 설정 및 초기화

### Agent Engine 생성 (Memory Bank 컨테이너)

```python
import vertexai
from vertexai.preview import reasoning_engines

# GCP 프로젝트 초기화
vertexai.init(project="my-project", location="us-central1")

# Agent Engine 인스턴스 생성 (Memory Bank 포함)
agent_engine = reasoning_engines.ReasoningEngine.create(
    display_name="vpp-memory-agent",
    config={
        "memory_bank": {
            "enabled": True,
            "ttl_days": 90,  # 90일 후 자동 만료
        }
    }
)
```

### Express Mode (API 키만으로 시작)

GCP 프로젝트 없이도 API 키로 즉시 시작 가능:
- Gmail 계정으로 가입
- API 키 발급
- Sessions + Memory Bank 바로 사용

---

## 3. ADK 통합

### VertexAiMemoryBankService

```python
from google.adk.memory import VertexAiMemoryBankService
from google.adk.sessions import VertexAiSessionService
from google.adk.runners import Runner
from google.adk.agents import Agent

# 서비스 초기화
session_service = VertexAiSessionService(
    agent_engine_id="projects/.../reasoningEngines/456"
)
memory_service = VertexAiMemoryBankService(
    agent_engine_id="projects/.../reasoningEngines/456"
)

# 세션 종료 시 메모리 저장 콜백
async def save_memory_callback(callback_context):
    await memory_service.add_session_to_memory(callback_context.session)

# 에이전트 정의
from google.adk.tools.preload_memory_tool import PreloadMemoryTool

agent = Agent(
    model="gemini-2.0-flash",
    name="vpp_monitor",
    instruction="VPP 모니터링 에이전트입니다. 사용자의 발전소 정보와 이력을 기억합니다.",
    tools=[PreloadMemoryTool()],
    after_agent_callback=save_memory_callback,
)

# Runner 실행
runner = Runner(
    agent=agent,
    app_name="vpp_agent",
    session_service=session_service,
    memory_service=memory_service,
)
```

### PreloadMemoryTool

세션 시작 시 기존 메모리를 자동으로 에이전트 컨텍스트에 로드:
- scope = {"user_id": current_user, "app_name": current_app}
- 해당 사용자의 모든 메모리를 검색하여 프롬프트에 주입
- 이전 세션의 컨텍스트가 새 세션에서도 유지

---

## 4. 메모리 생성

### 자동 생성 (GenerateMemories)

대화 이력에서 자동으로 메모리 추출 + 통합:

```python
# ADK에서 자동 (콜백을 통해)
async def save_memory_callback(callback_context):
    await memory_service.add_session_to_memory(callback_context.session)
    # 비동기로 백그라운드 처리
    # Extraction → Consolidation 자동 수행
```

**Extraction**: 대화에서 "의미 있는" 정보만 추출
- 설정된 topic에 매칭되는 정보
- few-shot 예시로 추출 품질 커스터마이징 가능

**Consolidation**: 새 정보를 기존 메모리와 통합
- 중복 정보 → 기존 메모리에 병합
- 모순 정보 → 최신 정보로 업데이트
- 신규 정보 → 새 메모리 생성

### 직접 생성 (CreateMemory)

에이전트가 직접 메모리를 쓰는 "memory-as-a-tool" 패턴:

```python
# Agent Engine SDK로 직접 메모리 삽입
memory = agent_engine.create_memory(
    scope={"user_id": "user_001", "app_name": "vpp_agent"},
    fact="Huawei 인버터 #3은 오후 2-4시에 과열로 효율이 3% 저하된다."
)
```

### 토픽 기반 추출 커스터마이징

```python
# Memory Bank 설정 시 토픽 정의
config = {
    "memory_bank": {
        "topics": [
            "사용자의 발전소 정보 (위치, 용량, 장비)",
            "인버터 장애 이력 및 패턴",
            "SMP 가격 선호 전략",
            "RTU 통신 설정 및 이슈"
        ],
        "few_shot_examples": [
            {
                "input": "우리 발전소는 세종시에 있는 3MW 태양광이에요.",
                "output": "사용자의 발전소는 세종시 소재 3MW 태양광 발전소이다."
            }
        ]
    }
}
```

---

## 5. 메모리 검색

### Scope 기반 전체 검색

```python
# 특정 사용자의 모든 메모리 조회
memories = agent_engine.list_memories(
    scope={"user_id": "user_001", "app_name": "vpp_agent"}
)
for mem in memories:
    print(f"- {mem.fact}")
```

### 유사도 검색 (Similarity Search)

임베딩 기반으로 현재 대화와 관련된 메모리만 검색:

```python
# 현재 질의와 가장 관련된 메모리 검색
relevant_memories = agent_engine.retrieve_memories(
    scope={"user_id": "user_001", "app_name": "vpp_agent"},
    query="인버터 효율이 떨어지는 원인이 뭐야?"
)
```

---

## 6. 거버넌스

### TTL (자동 만료)

```python
# 인스턴스 레벨 TTL 설정
config = {
    "memory_bank": {
        "ttl_days": 90  # 90일 후 자동 삭제
    }
}
```

### Memory Revisions (변경 이력)

메모리가 Consolidation으로 업데이트될 때마다 리비전 자동 생성:
- 원본 fact → 업데이트된 fact 추적
- 언제, 왜 변경되었는지 감사 가능

### IAM 조건부 접근제어

```python
# 특정 사용자의 메모리에만 접근 가능하도록 제한
# IAM Condition: resource.scope.user_id == "user_001"
```

---

## 7. 프로덕션 배포 패턴

### Agent Engine Runtime 배포

```python
# ADK 에이전트를 Agent Engine에 배포
deployed = reasoning_engines.ReasoningEngine.create(
    display_name="vpp-agent-prod",
    agent=agent,
    requirements=["google-adk", "google-cloud-aiplatform"],
)

# 배포 후 REST API로 접근
# POST /query → {"class_method": "stream_query", "input": {...}}
```

### Cloud Run 배포

ADK 에이전트를 Cloud Run에 배포하되 Memory Bank는 원격 서비스로 사용:

```python
# Cloud Run에서 실행되는 에이전트
# VertexAiMemoryBankService는 원격 API 호출
memory_service = VertexAiMemoryBankService(
    agent_engine_id="projects/.../reasoningEngines/456"
)
# 동일한 Memory Bank 인스턴스를 여러 런타임에서 공유 가능
```

### InMemoryMemoryService (개발/테스트용)

```python
from google.adk.memory import InMemoryMemoryService

# 개발 시 로컬 메모리 (서버 종료 시 소멸)
memory_service = InMemoryMemoryService()
```

주의: 프로덕션에서는 반드시 VertexAiMemoryBankService 또는 DatabaseSessionService 사용
