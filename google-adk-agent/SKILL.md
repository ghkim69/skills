---
name: google-adk-agent
description: >
  Google Agent Development Kit(ADK) 기반 AI 에이전트 개발 전문 스킬. ADK 에이전트 설계, 구현, 배포를
  다루며, Agent Engine 런타임, Sessions, Memory Bank, 멀티 에이전트 오케스트레이션, 도구(Tools) 통합,
  Cloud Run/Agent Engine 배포를 포함한다.

  사용 시점: (1) "ADK로 에이전트 만들어줘", "Google ADK 사용법" 등의 요청,
  (2) Agent Engine 배포 또는 설정 질문,
  (3) ADK의 Sessions/Memory Bank/Tools 사용법,
  (4) Google Search, Code Execution 등 ADK 내장 도구 활용,
  (5) 멀티 에이전트 시스템 오케스트레이션 설계,
  (6) Gemini 모델 기반 에이전트 프로토타이핑,
  (7) ADK 에이전트를 Cloud Run 또는 Agent Engine Runtime에 배포,
  (8) A2A(Agent-to-Agent) 프로토콜 통합,
  (9) LangChain/LangGraph/CrewAI와 ADK 비교 또는 마이그레이션.
  Google ADK, Agent Engine, Gemini 에이전트 관련 질문이면 이 스킬을 반드시 사용할 것.
---

# Google ADK (Agent Development Kit) 에이전트 개발 가이드

## 개요

Google ADK는 AI 에이전트를 빠르게 빌드, 테스트, 배포하기 위한 오픈소스 프레임워크이다.
Gemini 모델을 기본으로 하되 다른 LLM도 지원하며, Agent Engine Runtime에 배포하여
프로덕션 수준의 에이전트를 운영할 수 있다.

**핵심 구성요소**:

| 구성요소 | 역할 | 비고 |
|---------|------|------|
| **Agent** | LLM + 도구 + 명령어의 결합체 | 기본 빌딩 블록 |
| **Runner** | 에이전트 실행 및 세션 관리 | 로컬/원격 실행 |
| **Sessions** | 대화 상태 영속화 | InMemory / Database / VertexAI |
| **Memory** | 장기 기억 (크로스 세션) | InMemory / VertexAI Memory Bank |
| **Tools** | 외부 기능 통합 | Google Search, Code Exec, MCP 등 |
| **Agent Engine** | 관리형 배포 런타임 | Auto-scaling, 모니터링 포함 |

---

## 빠른 시작

### 설치

```bash
pip install google-adk
```

### 최소 에이전트

```python
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

# 에이전트 정의
agent = Agent(
    model="gemini-2.0-flash",
    name="my_agent",
    instruction="당신은 도움이 되는 AI 어시스턴트입니다.",
)

# 세션 서비스 (개발용 InMemory)
session_service = InMemorySessionService()

# Runner 생성
runner = Runner(
    agent=agent,
    app_name="my_app",
    session_service=session_service,
)

# 세션 생성 및 실행
import asyncio

async def main():
    session = await session_service.create_session(
        app_name="my_app",
        user_id="user_001"
    )
    async for event in runner.run_async(
        user_id="user_001",
        session_id=session.id,
        new_message="안녕하세요!"
    ):
        if event.text:
            print(event.text)

asyncio.run(main())
```

---

## 에이전트 설계 패턴

### 단일 에이전트 + 도구

가장 기본적인 패턴. 하나의 에이전트가 여러 도구를 사용:

```python
from google.adk.agents import Agent
from google.adk.tools import google_search

agent = Agent(
    model="gemini-2.0-flash",
    name="search_agent",
    instruction="웹 검색을 통해 최신 정보를 찾아 답변합니다.",
    tools=[google_search],
)
```

### 멀티 에이전트 오케스트레이션

전문 에이전트들을 조합하는 패턴:

```python
from google.adk.agents import Agent
from google.adk.tools import agent_tool

# 전문 서브 에이전트 정의
research_agent = Agent(
    model="gemini-2.0-flash",
    name="researcher",
    instruction="시장 조사 및 데이터 수집을 전담합니다.",
    tools=[google_search],
)

analysis_agent = Agent(
    model="gemini-2.0-flash",
    name="analyst",
    instruction="수집된 데이터를 분석하고 인사이트를 도출합니다.",
)

# 오케스트레이터 에이전트
orchestrator = Agent(
    model="gemini-2.0-flash",
    name="orchestrator",
    instruction="""
    사용자 요청을 분석하여 적절한 전문 에이전트에게 위임합니다:
    - 정보 수집이 필요하면 → researcher 호출
    - 분석이 필요하면 → analyst 호출
    """,
    tools=[
        agent_tool.AgentTool(research_agent),
        agent_tool.AgentTool(analysis_agent),
    ],
)
```

### Memory 통합 에이전트

장기 기억을 활용하는 에이전트:

```python
from google.adk.memory import VertexAiMemoryBankService
from google.adk.sessions import VertexAiSessionService
from google.adk.tools.preload_memory_tool import PreloadMemoryTool

# 관리형 서비스 사용
session_service = VertexAiSessionService(agent_engine_id=AGENT_ENGINE_ID)
memory_service = VertexAiMemoryBankService(agent_engine_id=AGENT_ENGINE_ID)

# 세션 종료 시 메모리 자동 저장
async def save_memory(callback_context):
    await memory_service.add_session_to_memory(callback_context.session)

agent = Agent(
    model="gemini-2.0-flash",
    name="memory_agent",
    instruction="사용자의 선호도와 이력을 기억하여 개인화된 응답을 제공합니다.",
    tools=[PreloadMemoryTool()],
    after_agent_callback=save_memory,
)
```

---

## 세션 관리

### 세션 서비스 옵션

| 서비스 | 영속성 | 적합 환경 |
|--------|--------|----------|
| `InMemorySessionService` | 메모리 (재시작 시 소멸) | 개발/테스트 |
| `DatabaseSessionService` | SQLite/MySQL/PostgreSQL | 자체 호스팅 |
| `VertexAiSessionService` | 관리형 (완전 영속) | 프로덕션 |

### 세션 이벤트 흐름

```
CreateSession → user_id, app_name으로 새 세션 생성
      ↓
AppendEvent → 사용자 메시지, 에이전트 응답, 도구 호출 기록
      ↓
ListEvents → 대화 이력 조회 (에이전트 컨텍스트로 활용)
      ↓
GenerateMemories → 세션 종료 시 장기 메모리 생성 (선택)
```

---

## 도구 (Tools) 통합

### 내장 도구

| 도구 | 용도 |
|------|------|
| `google_search` | Google 검색 |
| `code_execution` | Python 코드 실행 |
| `PreloadMemoryTool` | 메모리 자동 로드 |
| `AgentTool` | 다른 에이전트를 도구로 사용 |

### MCP (Model Context Protocol) 도구

외부 서비스를 MCP 서버로 연결:

```python
from google.adk.tools import mcp_tool

# MCP 서버 연결
slack_tool = mcp_tool.MCPTool(
    server_url="https://mcp.slack.com/sse",
    name="slack"
)

agent = Agent(
    model="gemini-2.0-flash",
    name="slack_agent",
    instruction="Slack 메시지를 관리합니다.",
    tools=[slack_tool],
)
```

### 커스텀 도구 (Python 함수)

```python
from google.adk.tools import FunctionTool

def get_weather(city: str) -> str:
    """주어진 도시의 날씨를 조회합니다."""
    # 실제 API 호출 로직
    return f"{city}의 현재 날씨: 맑음, 22°C"

weather_tool = FunctionTool(func=get_weather)

agent = Agent(
    model="gemini-2.0-flash",
    name="weather_agent",
    tools=[weather_tool],
)
```

---

## 배포

### Agent Engine Runtime 배포

```python
from vertexai.preview import reasoning_engines

# 에이전트를 Agent Engine에 배포
deployed = reasoning_engines.ReasoningEngine.create(
    display_name="my-production-agent",
    agent=agent,
    requirements=["google-adk>=1.0.0"],
)

print(f"Deployed: {deployed.resource_name}")
# → projects/.../reasoningEngines/789

# REST API로 접근
# POST https://us-central1-aiplatform.googleapis.com/v1/
#   projects/.../reasoningEngines/789:query
```

### Inline Source 배포

코드를 직접 Agent Engine에 업로드:

```python
deployed = reasoning_engines.ReasoningEngine.create(
    display_name="inline-agent",
    src_dir="./agent_package",
    entrypoint_module="agent_package.agent",
    entrypoint_object="root_agent",
    class_methods=["stream_query", "create_session"],
    requirements=["google-adk>=1.0.0"],
)
```

### Cloud Run 배포

자체 인프라에서 에이전트 호스팅:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "agent.py", "--port", "8080"]
```

---

## A2A (Agent-to-Agent) 프로토콜

서로 다른 프레임워크의 에이전트 간 통신:

```python
# A2A 서버 (내 에이전트를 외부에 노출)
from a2a.server import A2AServer

server = A2AServer(agent=my_agent)
server.start(port=8080)

# A2A 클라이언트 (외부 에이전트 호출)
from a2a.client import A2AClient

client = A2AClient(url="https://other-agent.example.com")
response = await client.send_task("시장 분석해줘")
```

---

## 프레임워크 비교

| 항목 | Google ADK | LangChain/LangGraph | CrewAI |
|------|-----------|-------------------|--------|
| LLM | Gemini 네이티브 (+ 타 모델) | 모델 중립 | 모델 중립 |
| 메모리 | Memory Bank (관리형) | 커스텀 구현 | 내장 기본 |
| 세션 | 관리형 Sessions | 커스텀 구현 | 없음 |
| 배포 | Agent Engine (1-click) | 자체 구현 | 자체 구현 |
| 모니터링 | 내장 대시보드 | 커스텀 | 커스텀 |
| 멀티에이전트 | AgentTool + A2A | LangGraph | 역할 기반 |
| 학습 곡선 | 중간 | 높음 | 낮음 |

---

## 참조 문서

- `references/adk-agent-patterns.md`: 에이전트 설계 패턴 상세 (단일, 멀티, 계층형)
- `references/adk-deployment-guide.md`: Agent Engine / Cloud Run 배포 체크리스트
- 공식 문서: https://google.github.io/adk-docs/
- Agent Engine: https://docs.cloud.google.com/agent-builder/agent-engine/overview
