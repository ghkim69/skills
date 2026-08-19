---
name: human-ai-sdlc
description: >
  Human-AI 협업 기반 소프트웨어 개발 프로세스 혁신 및 성능 개선 스킬.
  arXiv:2603.20028 "Orchestrating Human-AI Software Delivery" 논문의 실증 연구
  (3개 소프트웨어 현대화 프로그램 종단 분석)에서 도출된 패턴을 적용한다.

  다음 요청이 들어오면 반드시 이 스킬을 사용할 것:
  - "개발 프로세스 개선해줘", "SDLC에 AI 도입하려는데", "소프트웨어 현대화 계획"
  - "AI 코딩 도구 도입 전략", "개발팀 생산성 향상", "Human-AI 협업 워크플로우"
  - "레거시 시스템 현대화", "AI 에이전트를 개발 파이프라인에 통합"
  - "개발 속도 개선", "코드 품질 향상", "기술 부채 해소 전략"
  - "CI/CD에 AI 접목", "AI 기반 코드 리뷰", "자동화 테스트 강화"
  - 소프트웨어 팀의 AI 도입 ROI 분석, 역할 재정의, 거버넌스 설계 관련 모든 요청
---

# Human-AI SDLC 혁신 스킬

## 이 스킬의 이론적 근거

**논문**: "Orchestrating Human-AI Software Delivery: A Retrospective Longitudinal Field Study of Three Software Modernization Programs" (Armesto & Kolb, 2026, arXiv:2603.20028)

**핵심 발견**: 단순 AI 도구 도입이 아닌 **오케스트레이션(Orchestration)** — 인간과 AI의 역할·책임·워크플로우를 체계적으로 설계하는 것이 성패를 결정한다.

---

## Phase 0: 현황 진단 (Assessment)

사용자의 요청을 받으면, 먼저 아래 4가지를 파악한다.

### 진단 체크리스트
```
1. 조직 컨텍스트
   □ 팀 규모 (개발자 수)
   □ 현재 기술 스택 (언어, 프레임워크, 인프라)
   □ 레거시 비중 (전체 코드베이스 중 %)
   □ 현재 SDLC 방법론 (Agile/Scrum, Waterfall, SAFe 등)

2. AI 도입 성숙도
   □ 현재 사용 중인 AI 도구 (Copilot, Cursor, Claude 등)
   □ AI 도구 사용 빈도 및 범위
   □ 개발자의 AI 리터러시 수준 (상/중/하)

3. 핵심 Pain Point
   □ 속도 문제 (배포 주기, PR 처리 시간)
   □ 품질 문제 (버그율, 기술 부채)
   □ 비용 문제 (인건비, 인프라비)
   □ 인력 문제 (온보딩, 이직률, 스킬 갭)

4. 목표 설정
   □ 6개월 내 달성 목표
   □ 1년 내 달성 목표
   □ 성공 지표 (KPI) 정의 여부
```

진단 정보가 부족하면 **[UNCERTAIN]** 태그를 달고 역질문한다.

---

## Phase 1: 오케스트레이션 아키텍처 설계

### 1-1. Human-AI 역할 분리 매트릭스

논문에서 도출된 **최적 역할 분배 원칙**:

| SDLC 단계 | AI 자율 처리 (High Automation) | Human-AI 협업 | Human 주도 (AI 보조) |
|-----------|-------------------------------|--------------|---------------------|
| **요구사항 분석** | 요구사항 문서 초안, 중복 탐지 | 우선순위 결정, 범위 조정 | 비즈니스 의사결정, 이해관계자 협상 |
| **설계** | 보일러플레이트 아키텍처, API 스펙 초안 | 아키텍처 리뷰, 트레이드오프 분석 | 핵심 아키텍처 결정, 보안 설계 |
| **구현** | 코드 생성, 단위 테스트, 문서화 | 복잡 로직 구현, 코드 리뷰 | 도메인 특화 알고리즘, 크리티컬 패스 |
| **테스트** | 테스트 케이스 생성, 회귀 테스트 | 엣지 케이스 설계, 탐색적 테스트 | 사용자 수용 테스트, 최종 승인 |
| **배포/운영** | 모니터링, 이상 탐지, 자동 롤백 | 장애 대응, 성능 튜닝 | 장애 최종 판단, SLA 협상 |

### 1-2. 오케스트레이션 레이어 3단계

```
Layer 3: Strategic (Human)
  └─ 비즈니스 목표, 아키텍처 결정, 거버넌스
  
Layer 2: Tactical (Human-AI Collaborative)  
  └─ 스프린트 계획, 기술 부채 우선순위, 코드 리뷰
  
Layer 1: Operational (AI-Autonomous)
  └─ 코드 생성, 테스트 실행, 문서 생성, 파이프라인 실행
```

---

## Phase 2: 도입 로드맵 설계

### 2-1. 3단계 점진적 도입 모델 (논문 검증 패턴)

**Stage 1: Augmentation (0~3개월)**
- 목표: 기존 워크플로우에 AI를 보조 도구로 통합
- 핵심 액션:
  - IDE 내 AI 코딩 어시스턴트 도입 (Copilot/Cursor/Claude)
  - AI 기반 코드 리뷰 파일럿 (PR 단위)
  - AI 테스트 케이스 생성 파일럿
- 성공 지표: 개발자 수용률 > 70%, 코드 작성 시간 20% 단축
- 리스크: AI 의존도 과잉, 코드 품질 검증 부재

**Stage 2: Integration (3~9개월)**
- 목표: SDLC 전 단계에 AI 에이전트 파이프라인 구축
- 핵심 액션:
  - CI/CD 파이프라인에 AI 품질 게이트 삽입
  - 요구사항 → 코드 → 테스트 자동화 체인 구성
  - 기술 부채 자동 탐지 및 리포팅 시스템
- 성공 지표: 배포 주기 40% 단축, 버그 재발률 30% 감소
- 리스크: 오케스트레이션 복잡도 증가, 팀 역할 혼란

**Stage 3: Orchestration (9~18개월)**
- 목표: Human-AI 협업 최적화, 자율 운영 수준 달성
- 핵심 액션:
  - 멀티 에이전트 시스템 도입 (기획/개발/QA/운영 에이전트)
  - AI 기반 아키텍처 권고 시스템
  - 조직 내 AI 거버넌스 프레임워크 확립
- 성공 지표: 전체 개발 리드타임 55%+ 단축, 기술 부채 해소율 60%
- 리스크: 과도한 자동화로 인한 인간 판단력 약화

### 2-2. 빠른 실행을 위한 Quick Win 목록

즉시 적용 가능한 고ROI 액션 (2주 내):

```markdown
1. **AI 코드 리뷰 자동화**
   - 도구: GitHub Copilot Code Review / CodeRabbit
   - 효과: PR 리뷰 시간 50% 단축
   - 비용: $19~49/user/month

2. **테스트 커버리지 자동 확장**
   - 도구: CodiumAI / Diffblue
   - 효과: 테스트 작성 시간 70% 단축
   - 비용: Free tier 존재

3. **문서 자동 생성**
   - 도구: Claude API / Swimm
   - 효과: 문서화 시간 80% 절감
   - 비용: API 사용량 기반

4. **커밋 메시지 표준화**
   - 도구: Claude + Git hooks
   - 효과: 코드베이스 추적성 즉시 개선
   - 비용: 거의 무료
```

---

## Phase 3: 성과 측정 프레임워크

### 3-1. 4대 핵심 지표 (논문 기반 검증 메트릭)

```
1. 속도 (Velocity)
   - Lead Time: 요구사항 → 프로덕션 배포까지 소요 시간
   - Cycle Time: 코딩 시작 → PR 머지까지 소요 시간
   - Deployment Frequency: 배포 빈도 (일/주/월)
   목표: 6개월 내 Cycle Time 40% 단축

2. 품질 (Quality)
   - Change Failure Rate: 배포 후 장애 발생률
   - Bug Escape Rate: QA 통과 후 프로덕션 버그율
   - Code Coverage: 자동 테스트 커버리지 %
   목표: Change Failure Rate < 5%

3. 생산성 (Productivity)  
   - AI-assisted Code Ratio: AI 생성/보조 코드 비율
   - Review Turnaround Time: PR 리뷰 완료 시간
   - Onboarding Time: 신규 개발자 생산성 도달 시간
   목표: AI-assisted Ratio > 40%

4. 기술 부채 (Technical Debt)
   - Debt Ratio: 기술 부채 코드 비율
   - Debt Remediation Rate: 월별 부채 해소율
   - SQALE Index: 소나큐브 기술 부채 점수
   목표: 월 5% 이상 부채 감소
```

### 3-2. 측정 대시보드 구성 권고

```
주간 리뷰: Lead Time, Deployment Frequency, Bug Escape Rate
월간 리뷰: Technical Debt Ratio, AI-assisted Ratio, Onboarding Time
분기 리뷰: 전체 ROI 계산, 역할 재정의 필요성 검토
```

---

## Phase 4: 리스크 및 거버넌스

### 4-1. 논문에서 식별된 3대 실패 패턴

```
실패 패턴 1: "AI 도구 과신"
- 증상: AI 출력물 검증 없이 프로덕션 반영
- 대응: 모든 AI 생성 코드에 Human Review Gate 의무화
- 정책: AI 자율 처리 범위를 명문화 (Agent Runbook)

실패 패턴 2: "역할 모호성"  
- 증상: AI가 할 일과 인간이 할 일이 불분명 → 책임 공백
- 대응: 위 역할 분리 매트릭스를 팀 헌장에 명문화
- 정책: 주요 결정에 Always Human-in-the-Loop 원칙 적용

실패 패턴 3: "점진적 자동화 없는 빅뱅 도입"
- 증상: 전면 도입 후 팀 혼란, 저항, 롤백
- 대응: 3단계 점진적 도입 모델 준수
- 정책: 파일럿 → 검증 → 확산 사이클 필수
```

### 4-2. 거버넌스 체크리스트

```
□ AI 생성 코드의 IP 소유권 정책 수립
□ 민감 데이터 AI 도구 노출 범위 정의
□ AI 도구 비용 모니터링 체계 구축
□ 개발자 역량 전환 교육 계획 (AI 감독·프롬프트 엔지니어링)
□ AI 오류 발생 시 에스컬레이션 프로세스
□ 정기 AI 도구 효과성 리뷰 (분기별)
```

---

## 출력 형식 가이드

사용자 요청 유형별 기본 출력 형식:

| 요청 유형 | 출력 형식 |
|----------|----------|
| "전략/로드맵 만들어줘" | Phase 0 진단 → Phase 1~2 맞춤 로드맵 → KPI 설정 |
| "지금 당장 뭐부터 해야 해?" | Quick Win 목록 + 우선순위 3개 액션 아이템 |
| "팀 설득 자료 필요해" | ROI 분석 + 리스크 완화 논거 + 경쟁사 벤치마크 |
| "도구 추천해줘" | 역할 분리 매트릭스 기반 단계별 도구 스택 |
| "측정 방법 알려줘" | 4대 핵심 지표 + 현재 수준 진단 질문 |

---

## 참조 자료

추가 심화 내용은 `references/` 디렉토리 참조:
- `references/tool-stack.md` — 도입 단계별 AI 도구 스택 비교표
- `references/roi-calculator.md` — Human-AI SDLC ROI 계산 공식
- `references/case-studies.md` — 논문 3개 현대화 프로그램 케이스 요약
