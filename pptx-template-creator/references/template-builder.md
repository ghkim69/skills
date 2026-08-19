# Template Builder Reference

python-pptx 기반 .pptx 템플릿 생성 상세 가이드.

---

## 설치 및 임포트

```python
pip install python-pptx pillow --break-system-packages -q
```

```python
from pptx import Presentation
from pptx.util import Inches, Pt, Cm, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
import copy
from lxml import etree
```

---

## 슬라이드 크기 설정 (16:9)

```python
prs = Presentation()
prs.slide_width = Inches(13.33)   # 33.87 cm
prs.slide_height = Inches(7.5)    # 19.05 cm
```

---

## Slide Master 접근

```python
slide_master = prs.slide_master
slide_master.background.fill.solid()
slide_master.background.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
```

---

## 공통 배경 도형 추가 (Slide Master에 적용)

```python
def add_header_bar(slide, color_hex, height_cm=2.0):
    """상단 헤더 바 추가"""
    from pptx.util import Cm
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        left=Cm(0), top=Cm(0),
        width=prs.slide_width, height=Cm(height_cm)
    )
    shape.fill.solid()
    r, g, b = tuple(int(color_hex.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
    shape.fill.fore_color.rgb = RGBColor(r, g, b)
    shape.line.fill.background()  # 테두리 없음
    return shape
```

---

## 레이아웃별 구현 패턴

### Cover 슬라이드
```python
def create_cover_layout(prs, dna):
    slide_layout = prs.slide_layouts[0]  # Blank layout 기반
    # 전체 배경 → Primary Color
    # 중앙 하단: 회사명 (H1 크기, White)
    # 하단 1/3: Secondary Color 바
    # 슬라이드 제목 Placeholder: 중앙 배치
    pass
```

### Content 2-Col 슬라이드
```python
def create_two_col_layout(prs, dna):
    # 좌측 50% / 우측 50% 분할
    # 각 컬럼에 제목 + 내용 Placeholder
    # 마진 적용: layout.margin_left_cm, margin_right_cm
    pass
```

---

## 텍스트 서식 적용

```python
def apply_text_style(text_frame, level, dna):
    """타이포그래피 DNA를 텍스트 프레임에 적용"""
    typo = dna['typography']['hierarchy'][level]
    para = text_frame.paragraphs[0]
    run = para.runs[0] if para.runs else para.add_run()
    
    run.font.size = Pt(typo['size'])
    run.font.bold = typo['weight'] in ['Bold', 'SemiBold']
    
    r, g, b = tuple(int(typo['color'].lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
    run.font.color.rgb = RGBColor(r, g, b)
    
    # 한글 폰트 적용
    rPr = run._r.get_or_add_rPr()
    rPr.set(qn('w:eastAsia'), dna['typography']['font_korean'])
```

---

## 도형 스타일 적용

```python
def apply_shape_style(shape, dna):
    """도형 DNA 적용"""
    shapes_dna = dna['shapes']
    
    # 모서리 둥글기
    if shapes_dna['corner_radius'] == 'rounded':
        shape.adjustments[0] = shapes_dna['corner_radius_pt'] / 100.0
    
    # 선 두께
    shape.line.width = Pt(shapes_dna['line_weight_pt'])
    
    # 그림자 제거
    if not shapes_dna['shadow']:
        sp = shape._element
        spPr = sp.find(qn('p:spPr'))
        # effectLst 제거
```

---

## 페이지 번호 / 로고 Placeholder

```python
def add_footer_elements(slide, dna):
    """하단 페이지 번호 + 로고 영역 추가"""
    layout = dna['layout']
    slide_w = prs.slide_width
    slide_h = prs.slide_height
    footer_h = Cm(layout['footer_height_cm'])
    
    # 페이지 번호 (우측 하단)
    txBox = slide.shapes.add_textbox(
        left=slide_w - Cm(3),
        top=slide_h - footer_h,
        width=Cm(2.5),
        height=footer_h
    )
    tf = txBox.text_frame
    tf.text = "<#>"  # 페이지 번호 placeholder
```

---

## 저장

```python
output_path = "/mnt/user-data/outputs/template.pptx"
prs.save(output_path)
print(f"템플릿 저장 완료: {output_path}")
```

---

## 주의사항

- `slide_layouts[0]`은 항상 Blank. 신규 레이아웃은 `slide_master.slide_layouts`에 추가
- 한글 폰트는 `eastAsia` 속성으로 별도 지정 필요
- Placeholder XML 직접 조작 시 `lxml.etree`로 OOXML 직접 편집
- 폰트 임베딩은 python-pptx 미지원 → 사용자가 PowerPoint에서 수동으로 저장 옵션 변경 필요
