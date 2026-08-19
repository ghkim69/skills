---
name: pptx-template-creator
description: >
  샘플 PPT 장표(.pptx 파일 또는 슬라이드 이미지)를 분석하여 재사용 가능한 PowerPoint 템플릿(.pptx)과
  디자인 스타일 가이드 문서를 자동 생성하는 스킬.
  분석 항목: 컬러 팔레트(HEX), 폰트/타이포그래피 계층, 레이아웃 구조, 도형/아이콘 스타일, 슬라이드 마스터 구성.
  출력: (1) 슬라이드 마스터가 적용된 .pptx 템플릿, (2) 한/영 디자인 스타일 가이드 .docx.
  다음 요청이 들어오면 반드시 이 스킬을 사용할 것:
  - "PPT 템플릿 만들어줘", "이 장표 스타일로 템플릿 뽑아줘", "pptx 템플릿 생성"
  - "이 PPT 디자인 분석해줘", "슬라이드 스타일 가이드 만들어줘"
  - .pptx 파일 또는 슬라이드 이미지를 첨부하고 "템플릿", "가이드", "스타일 추출" 언급 시
  - "기업 제안서 템플릿", "사업계획서 템플릿 만들어줘" 요청 포함
  위 키워드가 하나라도 있으면 이 스킬을 반드시 사용할 것.
---

# PPT 템플릿 생성 스킬

샘플 PPT를 분석 → 디자인 DNA 추출 → 재사용 가능한 템플릿 + 스타일 가이드 자동 생성.

---

## 워크플로우 (6단계)

```
[입력] .pptx / 이미지
    ↓
Phase 1: 입력 유형 감지 및 준비
    ↓
Phase 2: 디자인 DNA 분석 (5개 요소)
    ↓
Phase 3: 분석 결과 구조화 (JSON)
    ↓
Phase 4: .pptx 템플릿 생성
    ↓
Phase 5: 스타일 가이드 문서 생성
    ↓
[출력] template.pptx + style-guide.docx
```

---

## Phase 1: 입력 유형 감지 및 준비

### .pptx 파일 입력 시
```bash
# 1. 필요 패키지 설치
pip install python-pptx pillow --break-system-packages -q

# 2. 텍스트/구조 추출
python -m markitdown /mnt/user-data/uploads/sample.pptx

# 3. 썸네일 생성 (시각 확인용)
cp -r /mnt/skills/public/pptx/scripts /tmp/pptx_scripts
python /tmp/pptx_scripts/thumbnail.py /mnt/user-data/uploads/sample.pptx

# 4. XML 언팩 (raw 스타일 데이터 추출)
python /tmp/pptx_scripts/office/unpack.py /mnt/user-data/uploads/sample.pptx /tmp/pptx_unpacked/
```

이후 `extract_design.py` 스크립트로 디자인 요소 추출 (Phase 3 참조).

### 이미지 입력 시
Claude Vision으로 각 슬라이드 이미지를 직접 분석.  
이미지가 여러 장이면 **최대 5장**을 균등하게 선택하여 분석.  
→ Phase 2로 바로 진행.

---

## Phase 2: 디자인 DNA 분석 (5개 요소)

각 요소를 분석할 때 **기업 제안서/사업계획서** 맥락을 염두에 두고 판단.

### 🎨 요소 1: 컬러 팔레트
추출 항목:
- **Primary Color**: 가장 지배적인 색 (배경 또는 헤더)
- **Secondary Color**: 보조색 (강조, 아이콘)
- **Accent Color**: 포인트 컬러 (CTA, 숫자 강조)
- **Text Colors**: 제목/본문/캡션 각각의 색
- **Background Colors**: 슬라이드 배경색 (밝은/어두운 버전)

HEX 코드 + RGB 값 + 용도 설명 형태로 정리.

### 🔤 요소 2: 폰트/타이포그래피
추출 항목:
- 사용 폰트명 (한글/영문 각각)
- 폰트 계층 구조:

| 레벨 | 용도 | 폰트명 | 크기(pt) | 굵기 | 색상 |
|------|------|--------|---------|------|------|
| H1 | 슬라이드 제목 | - | - | - | - |
| H2 | 섹션 제목 | - | - | - | - |
| Body | 본문 | - | - | - | - |
| Caption | 출처/캡션 | - | - | - | - |

### 📐 요소 3: 레이아웃 구조
추출 항목:
- 슬라이드 크기 (16:9 / 4:3 / widescreen)
- 콘텐츠 영역 마진 (상/하/좌/우, cm 단위)
- 헤더/푸터 존재 여부 및 높이
- 그리드 컬럼 수 (1단/2단/3단 등)
- 로고/페이지 번호 위치

### 🔷 요소 4: 도형/아이콘 스타일
추출 항목:
- 도형 모서리 스타일 (직각 / 둥근 모서리 반경)
- 선 두께 및 색상
- 채우기 스타일 (솔리드 / 그라데이션 / 투명)
- 그림자/광선 효과 여부
- 아이콘 스타일 (라인 / 솔리드 / 컬러)
- 구분선(divider) 스타일

### 🖼️ 요소 5: 슬라이드 마스터 구성
추출 항목:
- 반복 등장하는 레이아웃 패턴 (표지 / 목차 / 본문 / 섹션구분 / 마무리)
- 각 레이아웃에서 고정 요소 vs 가변 콘텐츠 영역
- 배경 디자인 요소 (도형, 라인, 이미지 배치)

---

## Phase 3: 분석 결과 구조화

아래 JSON 구조로 분석 결과를 정리. 이후 Phase 4, 5의 입력으로 사용.

```json
{
  "design_dna": {
    "colors": {
      "primary": "#XXXXXX",
      "secondary": "#XXXXXX",
      "accent": "#XXXXXX",
      "text_title": "#XXXXXX",
      "text_body": "#XXXXXX",
      "background_light": "#XXXXXX",
      "background_dark": "#XXXXXX"
    },
    "typography": {
      "font_korean": "폰트명",
      "font_english": "Font Name",
      "hierarchy": {
        "h1": {"size": 32, "weight": "Bold", "color": "#XXXXXX"},
        "h2": {"size": 24, "weight": "SemiBold", "color": "#XXXXXX"},
        "body": {"size": 16, "weight": "Regular", "color": "#XXXXXX"},
        "caption": {"size": 11, "weight": "Regular", "color": "#XXXXXX"}
      }
    },
    "layout": {
      "slide_size": "16:9",
      "margin_top_cm": 1.5,
      "margin_bottom_cm": 1.5,
      "margin_left_cm": 2.0,
      "margin_right_cm": 2.0,
      "header_height_cm": 2.0,
      "footer_height_cm": 1.0,
      "logo_position": "top-right",
      "page_number_position": "bottom-right"
    },
    "shapes": {
      "corner_radius": "rounded",
      "corner_radius_pt": 4,
      "line_weight_pt": 1.5,
      "fill_style": "solid",
      "shadow": false,
      "icon_style": "line"
    },
    "slide_layouts": ["cover", "toc", "section", "content_1col", "content_2col", "closing"]
  }
}
```

---

## Phase 4: .pptx 템플릿 생성

분석된 `design_dna`를 기반으로 python-pptx로 템플릿 생성.  
**상세 구현은 [references/template-builder.md](references/template-builder.md) 참조.**

### 생성할 레이아웃 (최소 6종)

| # | 레이아웃명 | 용도 |
|---|-----------|------|
| 1 | Cover | 표지 슬라이드 |
| 2 | TOC | 목차 |
| 3 | Section Divider | 섹션 구분 |
| 4 | Content 1-Col | 단일 콘텐츠 |
| 5 | Content 2-Col | 2단 콘텐츠 비교 |
| 6 | Closing | 마무리/감사 |

### 핵심 원칙
- Slide Master에 공통 요소(로고, 배경 도형, 컬러) 적용
- 각 Layout은 Placeholder만 배치, 콘텐츠는 비워둠
- 폰트가 시스템에 없을 경우 **한글: 나눔고딕, 영문: Calibri** 폴백 사용

---

## Phase 5: 스타일 가이드 문서 생성

**상세 구현은 [references/style-guide-writer.md](references/style-guide-writer.md) 참조.**

### 문서 구성 (한/영 병기)

```
1. 브랜드 컬러 시스템 / Color System
   - 팔레트 시각화 표 (색상 블록 + HEX + RGB + 용도)

2. 타이포그래피 / Typography
   - 폰트 계층 테이블
   - 사용 예시

3. 레이아웃 가이드 / Layout Guide
   - 마진/여백 규칙
   - 그리드 시스템

4. 도형 & 아이콘 스타일 / Shape & Icon Style
   - 허용/금지 스타일 명시

5. 슬라이드 레이아웃 가이드 / Slide Layout Guide
   - 각 레이아웃 사용 시나리오
   - 와이어프레임 (텍스트 기반)

6. DO / DON'T
   - 자주 하는 실수 3~5가지
```

출력 형식: `.docx` (한국어 기본, 주요 용어 영문 병기)

---

## 출력 파일

| 파일명 | 형식 | 설명 |
|--------|------|------|
| `[브랜드명]_template.pptx` | .pptx | 슬라이드 마스터 포함 템플릿 |
| `[브랜드명]_style-guide.docx` | .docx | 디자인 스타일 가이드 |

모든 출력 파일은 `/mnt/user-data/outputs/`에 저장 후 `present_files`로 전달.

---

## 오류 처리

| 상황 | 대응 |
|------|------|
| 폰트 추출 불가 (.pptx 임베딩 안됨) | 나눔고딕/Calibri 폴백 + 사용자에게 원본 폰트명 확인 요청 |
| 이미지 해상도 낮음 | 분석 가능한 요소만 추출하고 불확실한 값은 `[UNCERTAIN]` 태그 |
| 컬러 추출 오류 | Claude Vision으로 이미지에서 직접 HEX 추정 |
| 슬라이드 1장만 제공 | 단일 슬라이드 기반 분석 진행, 레이아웃 다양성 제한 고지 |
