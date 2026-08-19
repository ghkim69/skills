---
name: biz-report-generator
description: >
  비즈니스 데이터 분석 보고서를 자동으로 생성하는 스킬. Excel, CSV, PDF, Word 파일을 입력받아
  KPI/실적 기반의 구조화된 분석 보고서를 마크다운과 PDF 형식으로 출력한다.
  Agent Memory 기반 자동 통합 패턴을 지원하여, 누적 데이터에서 교차 인사이트를 자동 생성하고
  이전 보고서 패턴을 학습하여 보고서 품질을 점진적으로 향상시킨다.

  사용 시점: (1) "보고서 만들어줘", "분석 보고서 작성해줘"와 같은 요청,
  (2) Excel/CSV/PDF/Word 파일을 첨부하고 분석을 요청할 때,
  (3) KPI, 실적, 매출, 성과 등 비즈니스 데이터 분석이 필요할 때,
  (4) 경영진 보고용 요약 자료 작성 요청,
  (5) 데이터를 보고서 형태로 정리해달라는 모든 요청,
  (6) 이전 보고서와의 연속성(트렌드 비교, 누적 인사이트)이 필요할 때,
  (7) 반복 보고서의 자동 인사이트 진화가 필요할 때.
  파일 첨부 없이 텍스트로 데이터를 설명하는 경우에도 이 스킬을 사용할 것.
---

# 비즈니스 데이터 분석 보고서 자동 생성 스킬

## 개요

이 스킬은 비즈니스 데이터(Excel, CSV, PDF, Word)를 받아 KPI/실적 기반의 전문적인 분석 보고서를 생성한다.
보고서는 경영진이 빠르게 의사결정할 수 있도록 두괄식(BLUF) 구조로 작성하며, 마크다운 초안과 PDF 최종본을 출력한다.

---

## 워크플로우

```
1. 입력 파악 → 2. 데이터 추출/정제 → 3. 분석 수행 → 4. 보고서 작성 → 5. PDF 변환
```

---

## Step 1: 입력 파악

사용자 요청에서 다음을 파악한다:

- **데이터 소스**: 첨부 파일 유형 (Excel, CSV, PDF, Word) 또는 텍스트 설명
- **분석 목적**: 보고서의 독자, 목적 (경영진 보고, 팀 공유, 투자자 제출 등)
- **기간**: 분석 대상 기간 (월, 분기, 연간)
- **강조 지표**: 특별히 부각할 KPI나 지표가 있는지

정보가 불명확하면 간결하게 역질문한다. 단, 파악 가능한 정보는 추론하고 넘어간다.

---

## Step 2: 데이터 추출 및 정제

### Excel / CSV 처리

```python
import pandas as pd

# CSV
df = pd.read_csv('/path/to/file.csv', encoding='utf-8-sig')

# Excel (특정 시트)
df = pd.read_excel('/path/to/file.xlsx', sheet_name=0)

# 기본 탐색
print(df.shape)
print(df.dtypes)
print(df.describe())
print(df.isnull().sum())
```

핵심 탐색 항목:
- 컬럼 구조와 데이터 타입
- 결측값 현황
- 수치형 컬럼의 기술통계 (min, max, mean, std)
- 날짜/기간 컬럼 식별

### PDF / Word 처리

```bash
# PDF 텍스트 추출
pip install markitdown --break-system-packages -q
python3 -c "
import subprocess
result = subprocess.run(['python3', '-m', 'markitdown', '/path/to/file.pdf'],
                       capture_output=True, text=True)
print(result.stdout[:3000])
"
```

추출 후 테이블, 수치, 기간 정보를 구조화된 딕셔너리로 파싱한다.

### 데이터 정제 원칙

- 숫자 컬럼에서 쉼표, 단위 제거 후 float 변환
- 날짜 컬럼을 `pd.to_datetime()`으로 파싱
- 중복 행 제거
- 이상치(±3σ)는 제거하지 말고 **주석으로 표기**

---

## Step 3: 분석 수행

데이터 성격에 따라 아래 분석을 선택적으로 수행한다:

### 필수 분석

| 분석 유형 | 산출물 | 사용 시점 |
|---------|-------|---------|
| 기간별 추이 | 성장률(%), MoM/YoY | 시계열 데이터 있을 때 |
| KPI 달성률 | 목표 대비 실적 (%) | 목표값 컬럼 있을 때 |
| 상위/하위 항목 | Top 5 / Bottom 5 | 카테고리형 데이터 있을 때 |
| 분포 요약 | 평균, 중앙값, 범위 | 수치형 데이터 있을 때 |

### 계산 예시

```python
# 성장률
df['growth_pct'] = df['value'].pct_change() * 100

# 달성률
df['achievement_pct'] = (df['actual'] / df['target']) * 100

# 누계 합산
df['cumulative'] = df['value'].cumsum()

# 전기 대비
df['vs_prev'] = df['value'] - df['value'].shift(1)
```

### 인사이트 도출 기준

분석 결과에서 다음 패턴을 포착한다:
- **긍정적 신호**: 전기 대비 +10% 이상 성장, 목표 달성률 90% 초과
- **경고 신호**: 3개월 연속 하락, 달성률 70% 미만, 특정 항목의 급격한 이상
- **주목할 기회**: 성장률 상위 항목, 비용 절감 여지

---

## Step 4: 보고서 작성

반드시 아래 구조를 따른다. 섹션 순서를 바꾸지 않는다.

```markdown
# [보고서 제목] — [기간]

> **핵심 요약 (3줄 이내)**: 가장 중요한 결론과 숫자를 먼저 제시한다.
> 예: "3분기 매출 12.3억원, 전년 동기 대비 +18.2%. 목표 달성률 94%.
> 온라인 채널이 전체 성장의 67%를 주도."

---

## 1. 분석 개요

| 항목 | 내용 |
|-----|-----|
| 분석 기간 | |
| 데이터 출처 | |
| 주요 지표 수 | |
| 분석 목적 | |

---

## 2. 핵심 KPI 현황

각 지표를 표로 정리. 달성률과 전기 대비 변화를 함께 표기.

| KPI | 목표 | 실적 | 달성률 | 전기 대비 |
|-----|-----|-----|-------|--------|
| ... | ... | ... | ...% | ▲/▼...% |

---

## 3. 상세 분석

### 3.1 [주요 지표 추이]
- 추이 데이터를 마크다운 테이블로 표현
- 눈에 띄는 변곡점에 ✅ 또는 ⚠️ 표시

### 3.2 [카테고리/항목별 분석]
- 기여도 분석, 상위/하위 항목 정리

### 3.3 [특이사항 / 이상 패턴]
- 데이터에서 발견한 예외적 수치나 패턴

---

## 4. 인사이트 및 시사점

- **강점**: [구체적 수치 기반]
- **리스크**: [구체적 수치 기반]
- **기회**: [데이터에서 발견된 패턴]

---

## 5. 권고 액션

| 우선순위 | 액션 | 근거 | 담당 | 기한 |
|--------|-----|-----|-----|-----|
| 🔴 High | | | | |
| 🟡 Mid | | | | |
| 🟢 Low | | | | |

---

*분석 기준일: [날짜] | 작성: Claude AI*
```

### 작성 원칙

- **수치는 구체적으로**: "매출이 증가했다" ❌ → "매출 12.3억, 전월 대비 +8.2%" ✅
- **불확실한 데이터는 명시**: "[UNCERTAIN: 목표값 미제공, 업계 평균 기준 추정]"
- **표 우선**: 비교/나열은 글이 아닌 표로 표현
- **단위 일관성**: 보고서 전체에 동일한 단위(억원, 천 단위, % 등) 사용
- 과도한 수식어나 미사여구 없이 사실과 수치 중심으로 작성

---

## Step 5: PDF 변환

마크다운 보고서를 완성한 후 PDF로 변환한다.

```bash
pip install weasyprint markdown --break-system-packages -q
```

```python
import markdown
from weasyprint import HTML, CSS

# 마크다운 → HTML → PDF
with open('/path/to/report.md', 'r') as f:
    md_content = f.read()

html_content = markdown.markdown(md_content, extensions=['tables', 'extra'])

# 전문적인 CSS 스타일 적용
css = CSS(string='''
    @page { margin: 2cm; size: A4; }
    body { font-family: "Noto Sans KR", Arial, sans-serif; font-size: 11pt; line-height: 1.6; color: #333; }
    h1 { font-size: 18pt; color: #1a1a2e; border-bottom: 2px solid #1a1a2e; padding-bottom: 8px; }
    h2 { font-size: 14pt; color: #16213e; margin-top: 20px; }
    h3 { font-size: 12pt; color: #0f3460; }
    table { width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 10pt; }
    th { background: #1a1a2e; color: white; padding: 8px; text-align: left; }
    td { border: 1px solid #ddd; padding: 7px; }
    tr:nth-child(even) { background: #f8f9fa; }
    blockquote { background: #f0f4ff; border-left: 4px solid #4a6cf7; padding: 12px 16px; margin: 12px 0; }
    code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-family: monospace; }
''')

full_html = f'''<!DOCTYPE html>
<html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR&display=swap" rel="stylesheet">
</head><body>{html_content}</body></html>'''

HTML(string=full_html).write_pdf('/path/to/report.pdf', stylesheets=[css])
print("PDF 생성 완료")
```

한글 폰트가 없는 환경이라면:
```bash
apt-get install -y fonts-noto-cjk 2>/dev/null || true
```

---

## 출력 파일 저장

최종 파일은 `/sessions/.../mnt/outputs/` 에 저장한다:

```
outputs/
├── report_[제목]_[날짜].md     # 편집 가능한 마크다운 초안
└── report_[제목]_[날짜].pdf    # 최종 PDF 보고서
```

사용자에게 두 파일 모두 `computer://` 링크로 제공한다.

---

## 오류 처리

| 상황 | 대응 |
|-----|-----|
| 인코딩 오류 | `encoding='utf-8-sig'` 또는 `'cp949'` 시도 |
| 날짜 파싱 실패 | `pd.to_datetime(..., errors='coerce')` 후 NaT 행 표시 |
| PDF 한글 깨짐 | `apt-get install fonts-noto-cjk` 실행 |
| 데이터 없음 | 해당 섹션 생략 후 사용자에게 명시 |
| weasyprint 설치 실패 | `pdfkit` 또는 `reportlab`으로 대체 |

---

## Agent Memory 기반 보고서 자동 진화

### 개요

반복적으로 생성되는 보고서(월간, 분기별)에서 Agent Memory 패턴을 적용하면:
- **이전 보고서 인사이트가 축적**되어 트렌드 분석이 자동 심화
- **보고서 수신자의 피드백 패턴**을 학습하여 강조점 자동 조정
- **교차 데이터 인사이트**가 회차를 거듭할수록 풍부해짐

### 보고서 Memory 3-Agent 패턴

```
┌────────────────────────────────────────────────────┐
│              Report Memory Orchestrator              │
├──────────────┬──────────────────┬───────────────────┤
│              │                  │                   │
▼              ▼                  ▼                   │
┌────────────┐ ┌────────────────┐ ┌─────────────────┐│
│  Ingest    │ │  Consolidate   │ │    Query         ││
│  Agent     │ │    Agent       │ │    Agent         ││
├────────────┤ ├────────────────┤ ├─────────────────┤│
│이번 기 데이터│ │전월 대비 변화점│ │"핵심 포인트?"   ││
│이전 보고서  │ │반복 패턴 식별  │ │"리스크 요인?"   ││
│피드백/코멘트│ │개선 기회 도출  │ │"전략 제안?"     ││
│시장 컨텍스트│ │경영진 관심사항│ │출처 기반 응답   ││
└────────────┘ └────────────────┘ └─────────────────┘│
└────────────────────────────────────────────────────┘
```

### Step 0 (선택): 보고서 메모리 축적

기존 Step 1~5 워크플로우 앞에 선택적으로 추가:

**이전 보고서가 있을 때**:
```python
# 이전 보고서를 IngestAgent로 메모리화
previous_reports = [
    "report_2026_Q1.pdf",
    "report_2026_01.xlsx",
    "feedback_ceo_comments.txt"
]

for report in previous_reports:
    ingest_agent.process({
        "file": report,
        "type": "historical_report",
        "importance": 0.7
    })

# ConsolidateAgent로 누적 인사이트 생성
consolidation = consolidate_agent.process(
    get_unconsolidated_memories()
)
# → "3개월 연속 온라인 채널 매출 +15%, 오프라인 -3%"
# → "경영진은 원가율 데이터에 가장 많은 코멘트를 남김"
# → "B2B 계약 감소와 경쟁사 가격 인하 시기 일치"
```

### 자동 인사이트 진화 예시

| 보고서 회차 | 기본 분석 | Agent Memory 추가 인사이트 |
|-----------|----------|--------------------------|
| 1월 | 매출 12.3억, YoY +18% | (초기, 축적 없음) |
| 2월 | 매출 11.8억, MoM -4% | "1월 설 특수 제외 시 실질 +2% 성장 [Memory #3]" |
| 3월 | 매출 13.1억, MoM +11% | "온라인 성장 3개월 연속, 오프라인 2개월 연속 하락 패턴 [Consolidation #5]" |
| Q1 요약 | 누계 37.2억 | "B2B 계약 감소 ↔ 경쟁사 가격인하 상관관계 확인 [Consolidation #8]. 원가율은 경영진 핵심 관심사항 [Memory #12]" |

### 보고서 작성 시 메모리 활용

Step 4 (보고서 작성)에서 메모리가 있으면 아래 섹션을 추가:

```markdown
## 6. 누적 인사이트 (Agent Memory 기반)

> 이전 보고서 분석과 교차 대조하여 도출된 인사이트입니다.

### 지속 트렌드
- [N개월 연속 패턴] [Memory 출처]

### 신규 발견
- [이번 기에 새로 발견된 교차 인사이트] [Consolidation 출처]

### 이전 권고사항 이행 현황
| 이전 권고 | 이행 여부 | 현재 결과 |
|---------|---------|---------|
| ... | ✅/⏳/❌ | ... |
```

### 메모리 저장 구조

```json
{
  "type": "report_memory",
  "report_period": "2026-Q1",
  "key_metrics": {
    "revenue": 3720000000,
    "growth_yoy": 0.18,
    "top_channel": "online"
  },
  "insights": [
    "온라인 채널이 전체 성장의 67% 주도",
    "B2B 계약 감소 추세 시작"
  ],
  "stakeholder_feedback": [
    "CEO: 원가율 상세 분석 요청",
    "CFO: 현금흐름 예측 추가 요청"
  ],
  "recommended_actions": [
    {"action": "온라인 투자 확대", "status": "approved"},
    {"action": "B2B 원인 분석", "status": "pending"}
  ]
}
```
