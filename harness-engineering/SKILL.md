---
name: harness-engineering
description: >
  AI 에이전트 Harness Engineering 설계 및 구현 전문 스킬. Harness는 AI 모델을 감싸는
  인프라 계층으로, 장기 실행 에이전트의 Context Engineering, 도구 호출 관리, 상태 유지,
  피드백 루프, 아키텍처 제약 적용을 담당한다. OpenAI Codex Harness, Anthropic Claude Agent SDK,
  LangChain DeepAgents 등 주요 프레임워크의 패턴을 다룬다.

  사용 시점: (1) "에이전트 harness 설계해줘", "harness engineering 적용해줘" 요청,
  (2) 장기 실행(multi-context-window) 에이전트 아키텍처 설계,
  (3) AI 에이전트의 Context Engineering 전략 수립,
  (4) 에이전트 초기화(Initializer Agent) 및 점진적 진행(Incremental Progress) 패턴,
  (5) 에이전트 Drift 방지, Garbage Collection, Golden Principles 적용,
  (6) 에이전트가 레포지토리를 이해하고 작업할 수 있도록 환경 구성,
  (7) Claude Agent SDK, LangChain DeepAgents, 코딩 CLI 기반 에이전트 시스템 설계,
  (8) 에이전트 벤치마크/신뢰성(Durability) 평가 시스템 설계,
  (9) Context Compaction, Offloading, Summarization 전략,
  (10) "에이전트가 100번째 도구 호출에서도 안정적으로 작동하게 하려면?"
  에이전트 인프라, 제어 시스템, 피드백 루프, 장기 실행 관련 질문이면 이 스킬을 반드시 사용할 것.
---

# Harness Engineering: AI 에이전트 인프라 설계 가이드

## 개요

**Harness**는 AI 모델을 감싸는 **운영 인프라**로, 에이전트가 장기간 안정적으로 작업을 수행할 수 있게 한다.
단순한 프롬프트나 도구 호출을 넘어, **환경 설계, 피드백 루프, 제어 시스템**을 포괄하는 상위 개념이다.

### 컴퓨터 비유

| 컴퓨터 요소 | AI 에이전트 대응 | 역할 |
|------------|-----------------|------|
| **CPU** | AI 모델 (GPT, Claude, Gemini) | 원시 처리 능력 |
| **RAM** | Context Window | 제한된 휘발성 작업 메모리 |
| **OS** | **Agent Harness** | 컨텍스트 관리, 도구 드라이버, 부팅 시퀀스 |
| **Application** | Agent Logic | 하네스 위에서 실행되는 사용자 로직 |

**핵심 통찰**: 개발자의 역할이 "코드 작성"에서 **"환경 설계 + 의도 명세 + 피드백 제공"**으로 이동한다.

---

## Harness의 3대 핵심 컴포넌트

### 1. Context Engineering

> "에이전트 관점에서 컨텍스트 내에서 접근할 수 없는 것은 사실상 존재하지 않는다."

**목표**: 각 모델 호출 시 **최적의 정보**를 포함하고 불필요한 정보를 제외

| 기법 | 설명 | 적용 시점 |
|------|------|----------|
| **Context Isolation** | 서브태스크를 분리하여 혼란 방지 | 복잡한 멀티스텝 작업 |
| **Context Reduction** | 불필요/오래된 정보 압축/제거 | 컨텍스트 윈도우 85% 도달 시 |
| **Context Retrieval** | 필요한 문서/정보를 적시에 주입 (RAG) | 도메인 지식 필요 시 |
| **Offloading** | 대용량 도구 입출력을 파일시스템으로 이동 | 20,000+ 토큰 초과 시 |
| **Summarization** | 대화 이력을 요약으로 대체 | 윈도우 한계 도달 시 |

**Claude Agent SDK Compaction 패턴**:
```
[85% 윈도우 도달]
  ↓
[오래된 도구 호출 → 파일 포인터로 대체]
  ↓
[대화 이력 → LLM 요약 생성]
  ↓
[최근 10% 메시지만 유지]
```

### 2. Architectural Constraints (아키텍처 제약)

> "제약이 속도를 가능하게 한다. 100명 엔지니어 규모에서나 필요한 아키텍처가 에이전트에겐 초기 필수조건이다."

**OpenAI Harness의 계층 구조**:
```
Types → Config → Repo → Service → Runtime → UI
  ↓        ↓        ↓        ↓          ↓        ↓
 순방향 의존만 허용 / 역방향 의존 금지 (Linter로 강제)
```

**Cross-cutting Concerns**: Auth, Connectors, Telemetry, Feature Flags → 단일 `Providers` 인터페이스로 진입

**적용 기법**:
- Custom Linters: 의존성 방향, 네이밍 컨벤션, 파일 크기 제한
- Structural Tests: 계층 경계 위반 자동 감지
- "Taste Invariants": 구조화된 로깅, 스키마 명명 규칙

### 3. Feedback Loops & Garbage Collection

> "에이전트가 실패하면 '더 열심히'가 아니라 '무엇이 부족한가? 어떻게 레포에 인코딩할 것인가?'를 묻는다."

**피드백 루프**:
```
[에이전트 실패 관찰]
  ↓
[원인 분석: 도구 부족? 가드레일 부족? 문서 부족?]
  ↓
[수정 사항을 레포지토리에 반영 (에이전트가 직접)]
  ↓
[다음 에이전트 세션에 적용]
```

**Garbage Collection (AI Slop 정리)**:
- 초기: 매주 금요일 20% 시간을 "AI 생성 코드 정리"에 투입 → **확장 불가**
- 개선: **Golden Principles**를 레포에 직접 인코딩 + 자동화된 정리 프로세스
- 결과: 에이전트가 기존 패턴을 복제할 때 발생하는 drift를 기계적으로 교정

---

## 장기 실행 에이전트 패턴: Initializer + Coding Agent

Anthropic의 "Effective Harnesses for Long-Running Agents" 핵심 패턴:

### 문제

단일 프롬프트("claude.ai 클론 만들어")로 프로덕션 앱 구축 → **실패**

**실패 패턴 1**: One-shotting (한번에 전체 구현 시도) → 컨텍스트 중간에 소진 → 절반 완성된 기능
**실패 패턴 2**: Premature Completion (조기 완료 선언) → 일부 기능 구현 후 "완료" 선언

### 해결: 2-Agent 분리

```
┌───────────────────────────────────────────────────────────┐
│                    첫 번째 세션                            │
│  ┌─────────────────────────────────────────────────────┐  │
│  │              Initializer Agent                       │  │
│  │  - init.sh 스크립트 생성                             │  │
│  │  - feature_list.json 작성 (200+ 기능, 모두 failing)  │  │
│  │  - claude-progress.txt 초기화                       │  │
│  │  - 초기 git commit 생성                              │  │
│  └─────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────┘
                              ↓
┌───────────────────────────────────────────────────────────┐
│                  이후 모든 세션                            │
│  ┌─────────────────────────────────────────────────────┐  │
│  │               Coding Agent                          │  │
│  │  1. pwd 확인                                        │  │
│  │  2. git log + progress.txt 읽기                     │  │
│  │  3. feature_list.json에서 다음 기능 선택            │  │
│  │  4. 단일 기능 구현                                   │  │
│  │  5. 브라우저 자동화로 E2E 테스트                     │  │
│  │  6. passes: true로 변경                             │  │
│  │  7. git commit + progress 업데이트                  │  │
│  │  8. 깔끔한 상태로 세션 종료                          │  │
│  └─────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────┘
```

### 핵심 아티팩트

**feature_list.json** (JSON으로 유지 - 모델이 수정하기 어려움):
```json
{
  "category": "functional",
  "description": "New chat button creates a fresh conversation",
  "steps": [
    "Navigate to main interface",
    "Click the 'New Chat' button",
    "Verify a new conversation is created"
  ],
  "passes": false
}
```

**claude-progress.txt**:
```
## Session 5 - 2026-03-20 14:30
- Implemented: Chat message streaming
- Fixed: Sidebar scroll overflow bug
- Next: User authentication flow
- Notes: Auth requires OAuth setup, see docs/auth.md
```

**init.sh**:
```bash
#!/bin/bash
npm install
npm run dev &
sleep 5
echo "Dev server running at http://localhost:3000"
```

---

## Harness 구현 프레임워크 비교

| 프레임워크 | 특징 | 적합 시나리오 |
|-----------|------|--------------|
| **Claude Agent SDK** | Compaction 내장, 범용 도구 사용 | 장기 코딩 작업, 다중 컨텍스트 |
| **LangChain DeepAgents** | Skills 시스템, Subagent 위임, 가상 파일시스템 | 모듈형 복잡 에이전트 |
| **OpenAI Codex Harness** | 완전 에이전트 생성 코드베이스, 관찰성 통합 | AI-first 신규 프로젝트 |
| **Coding CLIs** (Claude Code, Cursor 등) | 특화된 vertical harness | 일상 개발 보조 |

### LangChain DeepAgents Harness 핵심 기능

```
┌─────────────────────────────────────────────────────────┐
│                  DeepAgents Harness                      │
├─────────────────────────────────────────────────────────┤
│ Planning    │ write_todos 도구, 상태 추적               │
├─────────────────────────────────────────────────────────┤
│ Filesystem  │ ls, read_file, write_file, edit_file,    │
│             │ glob, grep, execute (샌드박스)            │
├─────────────────────────────────────────────────────────┤
│ Subagents   │ task 도구로 서브에이전트 위임             │
│             │ → 컨텍스트 격리 + 병렬 실행               │
├─────────────────────────────────────────────────────────┤
│ Context     │ Offloading (20K 토큰 초과 시)             │
│ Management  │ Summarization (85% 윈도우 시)             │
│             │ Long-term Memory (CompositeBackend)       │
├─────────────────────────────────────────────────────────┤
│ HITL        │ interrupt_on 파라미터로 승인 게이트       │
├─────────────────────────────────────────────────────────┤
│ Skills      │ Progressive disclosure, SKILL.md 기반     │
├─────────────────────────────────────────────────────────┤
│ Memory      │ AGENTS.md 파일, 항상 로드                 │
└─────────────────────────────────────────────────────────┘
```

---

## Bitter Lesson과 Harness 설계 원칙

Rich Sutton의 "Bitter Lesson": **일반적 방법 + 연산이 수작업 지식을 이긴다**

### 실제 사례

- Manus: 6개월간 harness 5번 리팩토링 (경직된 가정 제거)
- LangChain: "Open Deep Research" 에이전트 1년간 3번 재설계
- Vercel: 에이전트 도구 80% 제거 → 더 적은 스텝, 더 적은 토큰, 더 빠른 응답

### 3대 설계 원칙

**1. 단순하게 시작 (Start Simple)**
```
❌ 복잡한 제어 흐름
✓ 견고한 원자적 도구 + 모델이 계획
✓ 가드레일, 재시도, 검증
```

**2. 삭제를 전제로 구축 (Build to Delete)**
```
❌ 모놀리식 에이전트 로직
✓ 모듈형 아키텍처
✓ 새 모델이 기존 로직 대체할 준비
```

**3. Harness가 데이터셋 (Harness is the Dataset)**
```
경쟁 우위 = 프롬프트 ❌
경쟁 우위 = Harness가 캡처한 Trajectories ✓

→ 에이전트 실패 시점의 데이터 → 다음 학습에 투입
```

---

## Context Durability: 새로운 병목

> "1% 리더보드 차이는 50단계 후 모델의 신뢰성을 측정하지 못한다."

**Durability**: 수백 번의 도구 호출 동안 모델이 지시를 얼마나 잘 따르는가

### 평가 지표

| 지표 | 설명 |
|------|------|
| **Step N Instruction Following** | N번째 도구 호출 후 지시 준수율 |
| **Context Rot Detection** | 언제 모델이 "피로해지는가" |
| **Recovery Rate** | 실패 후 정상 궤도 복귀 비율 |

### Harness의 역할

- Drift 감지: 모델이 100번째 스텝에서 지시를 벗어나는 시점 탐지
- 데이터 수집: 해당 trajectory를 학습 데이터로 피드백
- 결과: "피로하지 않는" 모델 학습

---

## 도메인별 Harness 패턴

### 패턴 1: VPP/에너지 모니터링 에이전트 Harness

```
Initializer:
  - 인버터 목록 + RTU 프로토콜 문서 로드
  - monitoring_tasks.json 초기화 (알람 조건, 임계값)
  - 기상 API + SMP API 연결 설정

Coding/Monitoring Agent:
  - 15분 주기 데이터 수집
  - 이상 탐지 → 알람 → 조치 권고
  - progress.txt에 이벤트 로그
  - 패턴 학습 → 임계값 자동 조정

Architectural Constraints:
  - 데이터 흐름: Sensor → RTU → Agent → Dashboard (단방향)
  - 인버터 제어 명령: 별도 승인 게이트 (HITL)
```

### 패턴 2: R&D 제안서 작성 에이전트 Harness

```
Initializer:
  - 과거 제안서 + 심사 피드백 로드
  - section_checklist.json 생성 (필수 섹션, 페이지 제한)
  - 참조 문서 (규격, 표준) 인덱싱

Writing Agent:
  - 섹션별 점진적 작성
  - 각 섹션 완료 시 자체 검토 (체크리스트 기반)
  - 시각화 필요 시 PaperBanana-viz 스킬 호출
  - passes: true로 변경 후 다음 섹션

Constraints:
  - 섹션 순서: 요약 → 필요성 → 목표 → 방법론 → 일정 → 예산
  - 각 섹션 3-4페이지 제한 (자동 검증)
```

### 패턴 3: 코드베이스 유지보수 에이전트 Harness

```
Initializer:
  - AGENTS.md 작성 (코딩 스타일, 아키텍처 원칙)
  - dependency_map.json 생성
  - test_coverage_baseline.json 스냅샷

Maintenance Agent:
  - 이슈 단위 작업
  - 변경 전: 관련 테스트 실행
  - 변경 후: 전체 테스트 + 커버리지 비교
  - git commit + PR 생성

Constraints:
  - 테스트 커버리지 하락 금지
  - 의존성 방향 위반 금지 (linter 강제)
  - PR당 변경 파일 10개 미만
```

---

## 설계 체크리스트

### 초기 설정

- [ ] **Initializer vs Coding Agent 분리 여부** 결정
- [ ] **feature_list.json** 또는 동등한 작업 목록 정의
- [ ] **progress.txt** 형식 정의 (다음 세션 인수인계)
- [ ] **init.sh** 환경 설정 스크립트 작성

### Context Engineering

- [ ] Compaction 전략: 언제, 어떻게 컨텍스트 압축?
- [ ] Offloading 임계값: 몇 토큰 초과 시 파일로 이동?
- [ ] Summarization 트리거: 윈도우 몇 % 도달 시?
- [ ] Long-term Memory 필요 여부 (CompositeBackend)

### Architectural Constraints

- [ ] 의존성 계층 정의 (Types → Config → ... → UI)
- [ ] Custom Linter 규칙 목록
- [ ] "Taste Invariants" 문서화 (네이밍, 로깅, 파일 크기)
- [ ] Structural Tests 범위 정의

### Feedback & Quality

- [ ] Drift 감지 메커니즘 (N번째 스텝 후 지시 준수율)
- [ ] Garbage Collection 자동화 (Golden Principles 인코딩)
- [ ] 에이전트 실패 시 데이터 수집 파이프라인
- [ ] E2E 테스트 통합 (Puppeteer, Playwright)

### HITL (Human-in-the-Loop)

- [ ] interrupt_on 대상 도구 목록 (위험한 작업)
- [ ] 승인 워크플로우 정의
- [ ] 에스컬레이션 경로

---

## 참조 문서

상세 구현 가이드가 필요할 때 아래 문서를 참조:

- `references/context-engineering-patterns.md`: Compaction, Offloading, Summarization 상세 구현
- `references/initializer-coding-agent.md`: 2-Agent 패턴 프롬프트 템플릿, 예제 코드
- `references/architectural-constraints.md`: Linter 규칙 예제, Structural Test 패턴

## 스크립트

- `scripts/harness_scaffold.py`: 새 프로젝트용 Harness 기본 구조 생성
- `scripts/context_analyzer.py`: 현재 컨텍스트 사용량 분석 + 최적화 제안
- `scripts/drift_detector.py`: 에이전트 Durability 테스트 실행
