---
name: paperbanana-viz
description: |
  PaperBanana 프레임워크(arXiv:2601.23265)의 5-에이전트 아키텍처를 Claude 내에서 구현하여
  논문 출판 수준의 학술 데이터 시각화를 자동 생성하는 스킬.
  Phase 1(선형 계획: Retriever→Planner→Stylist) + Phase 2(반복 루프: Visualizer↔Critic 최대 3라운드)
  구조로 방법론 다이어그램, 통계 차트, 시스템 아키텍처, 인포그래픽을 생성한다.
  출력 포맷: HTML Artifact(SVG), Mermaid 다이어그램, Python Matplotlib 코드.

  다음 요청이 들어오면 반드시 이 스킬을 사용할 것:
  - "논문 그림 만들어줘", "figure 생성", "학술 시각화", "논문 다이어그램"
  - "PaperBanana로 그려줘", "출판용 그림", "NeurIPS/ICML/ICLR 수준 figure"
  - 방법론 다이어그램, 아키텍처 그림, 통계 플롯, 인포그래픽 요청
  - 기존 스케치/손그림을 학술 수준으로 개선해달라는 요청
  - 논문 초록/방법론 텍스트를 시각화해달라는 요청
  - "연구 결과 시각화", "실험 결과 그래프", "모델 구조 그림" 요청 포함
---

# PaperBanana Visualization Skill

## 참고 자료

| 리소스 | URL |
|--------|-----|
| 논문 (arXiv) | https://arxiv.org/abs/2601.23265 |
| 공식 GitHub | https://github.com/dwzhu-pku/PaperBanana |
| Google Research (PaperVizAgent) | https://github.com/google-research/papervizagent |
| 오픈소스 확장판 | https://github.com/llmsresearch/paperbanana |
| 프로젝트 페이지 | https://dwzhu-pku.github.io/PaperBanana/ |
| 공식 웹앱 | https://paper-banana.org/ko |

---

## 개요

PaperBanana(Zhu et al., 2026)의 5-에이전트 아키텍처를 Claude 내에서 구현하여
출판 수준의 학술 일러스트레이션을 생성한다.

**지원 출력 유형:**
- 방법론 다이어그램 (모델 아키텍처, 파이프라인, 알고리즘 흐름)
- 통계 플롯 (막대, 산점도, 박스플롯, 히트맵) — Python Matplotlib 코드 기반
- 시스템 아키텍처 다이어그램 — Mermaid.js 또는 SVG
- 교육용 인포그래픽
- 기존 스케치의 미적 개선

---

## 워크플로우: 2단계 파이프라인

논문 원본의 구조를 정확히 따른다:

### Phase 1: 선형 계획 단계 (순차 1회 실행)

```
[입력] 텍스트 설명 / 논문 섹션 / 데이터 / 스케치
  ↓
Agent 1: RETRIEVER  → 그림 유형 분류 + 레퍼런스 패턴 식별
  ↓
Agent 2: PLANNER    → 구조화된 시각 레이아웃 계획 수립
  ↓
Agent 3: STYLIST    → NeurIPS/ICML 수준 미적 가이드라인 생성
```

### Phase 2: 반복 최적화 루프 (최대 3라운드)

```
Agent 4: VISUALIZER → 시각화 코드/SVG/Mermaid 생성
  ↓
Agent 5: CRITIC     → 4개 기준 평가 (충실도/간결성/가독성/미학)
  ↓
  ├── PASS (4개 기준 평균 ≥ 3.5) → 최종 출력
  └── FAIL → VISUALIZER에 수정 지침 전달 → 재생성 (최대 3라운드)
  ↓
[출력] 출판 수준 학술 그림
```

---

## 에이전트별 실행 지침 (상세 프롬프트 포함)

### Agent 1: RETRIEVER
**역할**: 입력 컨텍스트 분석 → 그림 유형 분류 → 최적 레이아웃 패턴 선택

**내부 프롬프트 템플릿:**
```
다음 학술 텍스트/데이터를 분석하여 아래 항목을 결정하라:
1. 그림 유형: [방법론 다이어그램 / 통계 플롯 / 아키텍처 / 인포그래픽 / 스타일 개선]
2. 유사 학술대회 스타일: [NeurIPS / ICML / ICLR / CVPR / ACL / 기타]
3. 핵심 구성요소: 텍스트에서 시각화해야 할 명사/모듈 목록 (최대 10개)
4. 데이터 흐름 방향: [좌→우 / 상→하 / 순환 / 병렬 / 계층]
5. 복잡도 등급: [단순(3-5 노드) / 중간(6-10 노드) / 복잡(11+ 노드)]
6. 레퍼런스 패턴: references/diagram-patterns.md 중 가장 유사한 패턴 번호

출력: 위 6개 항목을 [RETRIEVER 분석] 블록으로 출력
```

**출력 형식:**
```
[RETRIEVER 분석]
- 그림 유형: ___
- 스타일 벤치마크: ___
- 핵심 구성요소: [A, B, C, ...]
- 데이터 흐름: ___
- 복잡도: ___
- 적용 패턴: 패턴 N (패턴명)
```

---

### Agent 2: PLANNER
**역할**: RETRIEVER 결과 + 원본 텍스트 → 완전한 시각 명세서 생성

**내부 프롬프트 템플릿:**
```
RETRIEVER 분석 결과와 원본 텍스트를 바탕으로 시각화의 완전한 명세서를 작성하라.
- 각 노드는 ID, 레이블, 형태, 설명을 포함해야 한다
- 각 엣지는 소스 ID, 타겟 ID, 레이블(선택), 유형을 포함해야 한다
- 노드 그룹(점선 박스로 묶일 모듈 집합)을 식별하라
- 캔버스 비율: 논문 column width 기준 (단컬럼: 3.5인치, 전체폭: 7인치)
- 통계 플롯인 경우: 축 레이블, 데이터 범위, 범례 위치를 명시하라

출력: [PLANNER 레이아웃 계획] 블록
```

**출력 형식:**
```
[PLANNER 레이아웃 계획]
캔버스: [비율] × [추천 크기]
섹션 구조: [설명]

노드:
| ID | 레이블 | 형태 | 그룹 | 설명 |
|----|--------|------|------|------|
| N1 | Input  | rect | -    | 원시 데이터 입력 |
...

엣지:
| 소스 | 타겟 | 레이블 | 유형 |
|------|------|--------|------|
| N1   | N2   | encode | 실선 |
...

그룹:
- G1: [N1, N2] — "전처리 모듈" (점선 박스)
```

---

### Agent 3: STYLIST
**역할**: PLANNER 명세서 + 학회 스타일 → 완전한 미적 가이드라인 생성

**내부 프롬프트 템플릿:**
```
PLANNER 명세서와 [학회명] 스타일 기준으로 아래 미적 가이드라인을 생성하라.
NeurIPS/ICML/ICLR 기준: 간결하고 정보 밀도 높은 레이아웃, sans-serif 폰트, 흰 배경.
다음을 구체적으로 결정하라:
1. 주색/보조색/강조색 (HEX 코드)
2. 노드 유형별 배경색/테두리색
3. 폰트 크기 계층 (title/label/annotation)
4. 화살표 굵기/스타일 규칙
5. 여백 및 간격 규칙 (px 단위)

references/style-palettes.md의 분야별 팔레트를 우선 참조할 것.
```

**출력 형식:**
```
[STYLIST 가이드라인]
색상:
  주색: #______  (사용처: 주요 모듈 배경)
  보조색: #______  (사용처: 보조 모듈)
  강조색: #______  (사용처: 핵심 기여 모듈 테두리)
  중립색: #______  (사용처: 연결선, 비강조 요소)
  배경: #______

폰트: [폰트명]
  제목: ___pt bold
  노드 레이블: ___pt regular
  엣지 레이블: ___pt regular
  어노테이션: ___pt (최소 8pt)

선: 주요 경로 ___px 실선 / 보조 경로 ___px 점선
여백: 노드 패딩 ___px / 노드 간격 ___px
```

---

### Agent 4: VISUALIZER
**역할**: Phase 1 전체 결과 → 실행 가능한 시각화 코드/마크업 생성

**출력 유형 선택 로직:**

> ⚠️ **VISUALIZER 실행 전 반드시 사용자에게 포맷을 먼저 확인할 것.**
> Phase 1(RETRIEVER→PLANNER→STYLIST) 완료 직후, 코드 생성 전에 아래 질문을 출력한다:

> ✅ **다운로드 바 필수 체크리스트** — 코드 생성 완료 후 Artifact 출력 전 반드시 확인:
> - ① SVG 선택 → SVG + HTML + PNG 다운로드 버튼 3개 ( 고정 하단 바) 포함 필수
> - ② Mermaid 선택 → HTML 다운로드 버튼 1개 포함 필수
> - ③ Matplotlib 선택 →  다운로드 전용 HTML Artifact 별도 출력 필수
> - 다운로드 바 누락 시 **스킬 미준수**.  섹션의 템플릿을 반드시 삽입할 것.

```
[포맷 선택] 어떤 형식으로 출력할까요?

입력 유형에 따른 권장 옵션:
① SVG (HTML Artifact) — 정밀 레이아웃, 색상 완전 제어, 인터랙티브 [권장: 복잡 아키텍처]
② Mermaid.js (HTML Artifact) — 빠른 생성, ERD/시퀀스 특화 [권장: 단순 흐름도]
③ Python Matplotlib 코드 — 수치 데이터 플롯, PDF+PNG 저장 [권장: 통계 차트]
④ SVG + Mermaid 병렬 — 두 가지 모두 출력

선택해주세요 (번호 또는 이름):
```

수치 데이터가 명시적으로 포함된 경우에도 ③을 자동 선택하지 말고 위 질문을 먼저 출력한다.
사용자가 선택하지 않거나 "알아서 해줘"라고 하면 PLANNER의 복잡도 등급 기준으로 기본값 적용:
- 복잡도 단순/중간 → ② Mermaid
- 복잡도 복잡 → ① SVG
- 수치 데이터 포함 → ③ Matplotlib

#### 4-A. Python Matplotlib (통계 플롯 전용)

```python
# ===== PaperBanana-Skill: 출판 품질 설정 =====
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 10,
    'axes.linewidth': 0.8,
    'axes.spines.top': False,     # 학술 스타일: 상단 제거
    'axes.spines.right': False,   # 학술 스타일: 우측 제거
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'pdf.fonttype': 42,           # PDF 폰트 임베딩
    'ps.fonttype': 42,
})

# 저장 시 PDF + PNG 동시 출력 (반드시 포함)
fig.savefig('figure.pdf', dpi=300, bbox_inches='tight')
fig.savefig('figure.png', dpi=300, bbox_inches='tight')
plt.show()
```

수치 정확성 필수 원칙:
- 사용자 제공 데이터 값을 그대로 사용 (추정/반올림 금지)
- **단위 변환 금지**: 이종 단위(예: min, %, kWh)가 혼재할 경우 자동 변환하지 말고
  반드시 사용자에게 먼저 확인할 것. 변환이 필요한 이유와 방법을 제시하고 동의 후 진행.
  이중 Y축(twin axes) 사용이 원본 단위 보존의 우선 대안.
- 에러바: 사용자가 표준편차/표준오차를 제공한 경우 반드시 포함
- 축 범위: 데이터 범위 + 여백 10% 자동 계산

#### 4-B. Mermaid.js (단순 흐름도)

HTML Artifact에 포함:
```html
<div class="mermaid">
flowchart LR
    A["Input\nData"] --> B["Encoder"]
    B --> C{"Attention\nLayer"}
    C --> D["Decoder"]
    D --> E["Output"]
    style A fill:#2E86AB,color:#fff,stroke:none
    style E fill:#A23B72,color:#fff,stroke:none
</div>
<script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
<script>mermaid.initialize({startOnLoad:true, theme:'base',
  themeVariables:{primaryColor:'#2E86AB', edgeLabelBackground:'#fff'}});</script>
```

#### 4-C. SVG 직접 렌더링 (복잡 아키텍처)

HTML Artifact 내 인라인 SVG:
```html
<!DOCTYPE html>
<html>
<head>
<style>
  body { font-family: 'DejaVu Sans', Arial, sans-serif; background: white; }
  .node rect { rx: 6; ry: 6; }
  .node text { font-size: 11px; dominant-baseline: middle; text-anchor: middle; }
  .edge path { fill: none; stroke-width: 1.5; }
  .edge marker { fill: #555; }
  .group rect { fill: none; stroke-dasharray: 5,3; stroke-width: 1; rx: 8; }
  .group text { font-size: 9px; fill: #888; }
</style>
</head>
<body>
<svg viewBox="0 0 800 400" xmlns="http://www.w3.org/2000/svg" width="100%">
  <defs>
    <marker id="arrow" markerWidth="10" markerHeight="7"
            refX="9" refY="3.5" orient="auto">
      <polygon points="0 0, 10 3.5, 0 7" fill="#555"/>
    </marker>
  </defs>
  <!-- STYLIST 가이드라인에 따라 노드/엣지/그룹 배치 -->
  <!-- 노드: <g class="node"><rect .../><text ...>레이블</text></g> -->
  <!-- 엣지: <g class="edge"><path marker-end="url(#arrow)" .../></g> -->
  <!-- 그룹: <g class="group"><rect .../><text ...>그룹명</text></g> -->
</svg>
</body>
</html>
```

SVG 필수 규칙:
- `viewBox` 고정, `width="100%"`로 반응형
- 모든 텍스트는 `<text>` 요소 (이미지 임베딩 금지)
- 화살표는 `<marker>` + `<path>` (SVG 네이티브)
- 색상은 STYLIST 가이드라인 HEX 코드 그대로 사용

---

### Agent 5: CRITIC
**역할**: 생성된 결과물을 원본 입력과 4개 기준으로 평가 → Pass/Fail 결정

**평가 기준 (PaperBananaBench 공식 4개 차원):**

```
[CRITIC 평가 보고서] — Round N/3

1. 충실도 (Faithfulness): 원본 텍스트의 핵심 구성요소가 모두 포함됐는가?
   점수: [1-5]  이유: ___
   누락 항목: ___

2. 간결성 (Conciseness): 불필요한 요소, 중복 레이블, 과도한 장식이 없는가?
   점수: [1-5]  이유: ___
   제거 권고: ___

3. 가독성 (Readability): 흐름이 명확하고, 텍스트 겹침 없고, 폰트 크기 적절한가?
   점수: [1-5]  이유: ___
   개선 필요: ___

4. 미적 품질 (Aesthetics): 색상 조화, 정렬, 여백 균일, 학회 수준 수준인가?
   점수: [1-5]  이유: ___
   수정 권고: ___

평균 점수: ___ / 5
판정: [PASS ≥ 3.5 / FAIL < 3.5]

→ PASS: "✅ 기준 충족. 최종 출력합니다."
→ FAIL: "🔄 Round N+1 시작. VISUALIZER 수정 지침: [구체적 수정사항 목록]"
```

**연결 오류 집중 검토 항목** (PaperBanana 주요 실패 모드):
- 화살표 방향이 논리 흐름과 일치하는가?
- 중복 연결(동일 소스-타겟 쌍이 2개 이상)이 없는가?
- 고아 노드(연결 없는 노드)가 없는가?

---

## 입력 처리 가이드

| 입력 유형 | 처리 방법 |
|-----------|-----------|
| 논문 방법론 텍스트 | 직접 RETRIEVER에 전달 |
| 논문 초록 | 방법론 관련 문장만 추출 후 전달 |
| 원시 데이터 (CSV/표) | 통계 플롯 파이프라인으로 라우팅 |
| 손그림 스케치 이미지 | 스케치에서 구성요소 텍스트 추출 후 전달 |
| 기존 그림 개선 요청 | STYLIST부터 시작 (Retriever/Planner 단축) |

---

## 출력 형식 결정 트리

> ⚠️ **자동 선택 금지. Phase 1 완료 후 반드시 사용자에게 포맷을 먼저 확인한다.**
> (Agent 4: VISUALIZER 실행 전 포맷 선택 질문 출력 → 사용자 응답 후 생성 시작)

```
[사용자 포맷 선택 후]
├── ① SVG      → SVG HTML Artifact + 다운로드 버튼 (.svg, .html, .png)
├── ② Mermaid  → Mermaid HTML Artifact + 다운로드 버튼 (.html)
├── ③ Matplotlib → Python 코드 블록 + 다운로드 버튼 (.py)
└── ④ 병렬     → SVG + Mermaid 모두 출력
```

**포맷별 장단점:**

| 포맷 | 장점 | 단점 | 권장 케이스 |
|------|------|------|-------------|
| **SVG** | 완전한 레이아웃 제어, 색상 정밀 지정, 인터랙티브 | 코드 양 많음 | 복잡 아키텍처, 정밀 다이어그램 |
| **Mermaid** | 빠름, ERD/시퀀스 전용 문법 | 복잡 레이아웃 제한 | 단순 흐름도, ERD, 시퀀스 |
| **Matplotlib** | 수치 정확도 100%, 출판 규격 PDF | 코드 실행 필요 | 통계 플롯, 차트 전용 |

---

## 실행 시 응답 구조

```
## 🍌 PaperBanana Pipeline 실행

### ━━ Phase 1: 선형 계획 ━━

**[Agent 1: RETRIEVER]**
(분석 결과)

**[Agent 2: PLANNER]**
(레이아웃 명세서)

**[Agent 3: STYLIST]**
(미적 가이드라인)

### ━━ Phase 2: 반복 최적화 (Round 1/3) ━━

**[Agent 4: VISUALIZER]**
(코드 또는 SVG 또는 Mermaid — 실행 가능한 형태)

**[Agent 5: CRITIC]**
(4개 기준 평가 보고서)
(PASS → 최종 출력 / FAIL → Round 2 시작)

---
[최종 출력물]
```

---

## 제약 및 주의사항

- **수치 환각 방지**: 통계 플롯에서 데이터 값을 임의로 추정하지 말 것. 사용자 데이터가 없으면 명시적으로 요청
- **연결 오류 주의**: PaperBanana의 주요 실패 모드는 노드 간 연결 오류(중복 연결, 소스-타겟 불일치). Critic이 특히 집중 검토
- **폰트 임베딩**: PDF 저장 시 폰트 임베딩 옵션 활성화 (`metadata={'Creator': 'PaperBanana-Skill'}`)
- **컬러 접근성**: 색맹 친화 팔레트 우선 사용 (Okabe-Ito 또는 ColorBrewer)

---

## 다운로드 기능 구현

모든 HTML Artifact에는 아래 다운로드 버튼을 포함한다. 포맷별로 해당 버튼만 포함시킨다.

### SVG Artifact용 다운로드 바 (① SVG 선택 시)

```html
<!-- Artifact 최하단에 삽입 -->
<div id="dl-bar" style="position:fixed;bottom:0;left:0;right:0;background:#f8f9fa;
  border-top:1px solid #dee2e6;padding:10px 16px;display:flex;gap:8px;
  font-family:sans-serif;z-index:999;">
  <button onclick="dlSVG()" style="padding:6px 14px;background:#2E86AB;color:#fff;
    border:none;border-radius:4px;cursor:pointer;font-size:13px;">⬇ SVG 다운로드</button>
  <button onclick="dlHTML()" style="padding:6px 14px;background:#6c757d;color:#fff;
    border:none;border-radius:4px;cursor:pointer;font-size:13px;">⬇ HTML 다운로드</button>
  <button onclick="dlPNG()" style="padding:6px 14px;background:#28a745;color:#fff;
    border:none;border-radius:4px;cursor:pointer;font-size:13px;">⬇ PNG 다운로드</button>
</div>
<div style="height:52px"></div> <!-- 버튼 바 공간 확보 -->

<script>
function dlSVG() {
  const svg = document.querySelector('svg');
  const blob = new Blob([svg.outerHTML], {type:'image/svg+xml;charset=utf-8'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'figure.svg';
  a.click();
}
function dlHTML() {
  const blob = new Blob([document.documentElement.outerHTML],
    {type:'text/html;charset=utf-8'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'figure.html';
  a.click();
}
function dlPNG() {
  const svg = document.querySelector('svg');
  const canvas = document.createElement('canvas');
  const scale = 3; // 300dpi 상당
  const rect = svg.getBoundingClientRect();
  canvas.width = rect.width * scale;
  canvas.height = rect.height * scale;
  const ctx = canvas.getContext('2d');
  ctx.scale(scale, scale);
  const img = new Image();
  const svgData = 'data:image/svg+xml;charset=utf-8,' +
    encodeURIComponent(svg.outerHTML);
  img.onload = () => {
    ctx.drawImage(img, 0, 0);
    const a = document.createElement('a');
    a.href = canvas.toDataURL('image/png');
    a.download = 'figure.png';
    a.click();
  };
  img.src = svgData;
}
</script>
```

### Mermaid Artifact용 다운로드 바 (② Mermaid 선택 시)

```html
<!-- Mermaid 렌더링 완료 후 삽입 -->
<div id="dl-bar" style="position:fixed;bottom:0;left:0;right:0;background:#f8f9fa;
  border-top:1px solid #dee2e6;padding:10px 16px;display:flex;gap:8px;
  font-family:sans-serif;z-index:999;">
  <button onclick="dlHTML()" style="padding:6px 14px;background:#6c757d;color:#fff;
    border:none;border-radius:4px;cursor:pointer;font-size:13px;">⬇ HTML 다운로드</button>
</div>
<div style="height:52px"></div>

<script>
function dlHTML() {
  const blob = new Blob([document.documentElement.outerHTML],
    {type:'text/html;charset=utf-8'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'figure.html';
  a.click();
}
</script>
```

### Matplotlib 코드 다운로드 (③ Matplotlib 선택 시)

Matplotlib 코드 블록 출력 후 아래 HTML Artifact를 **별도로** 추가 출력한다:

```html
<!DOCTYPE html>
<html>
<body style="font-family:sans-serif;padding:20px;">
<p style="color:#555;font-size:14px;">아래 버튼으로 Python 코드를 다운로드하세요.</p>
<button id="dlBtn" style="padding:8px 18px;background:#2E86AB;color:#fff;
  border:none;border-radius:4px;cursor:pointer;font-size:14px;">⬇ .py 파일 다운로드</button>
<script>
// VISUALIZER가 생성한 Python 코드를 아래 변수에 삽입
const pyCode = `[VISUALIZER가 생성한 Python 코드 전체를 여기에 붙여넣기]`;
document.getElementById('dlBtn').onclick = () => {
  const blob = new Blob([pyCode], {type:'text/plain;charset=utf-8'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'figure.py';
  a.click();
};
</script>
</body>
</html>
```

> **구현 주의사항:**
> - PNG 다운로드는 `canvas.toDataURL()` 방식 사용 — 외부 라이브러리 불필요
> - `.py` 다운로드용 Artifact에서 `pyCode` 변수에 VISUALIZER 생성 코드 전체를 템플릿 리터럴로 삽입
> - Mermaid는 동적 렌더링 특성상 SVG 캡처 타이밍 이슈가 있을 수 있으므로 HTML 다운로드만 제공

- `references/style-palettes.md` — 학술 분야별 검증된 색상 팔레트 모음
- `references/diagram-patterns.md` — 논문 유형별 다이어그램 패턴 라이브러리
