# Style Guide Writer Reference

python-docx 기반 디자인 스타일 가이드 .docx 생성 가이드.

---

## 설치

```bash
pip install python-docx --break-system-packages -q
```

---

## 문서 구조 템플릿

```python
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# 페이지 여백 설정
section = doc.sections[0]
section.top_margin = Cm(2.0)
section.bottom_margin = Cm(2.0)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2.5)
```

---

## 섹션별 구현

### 1. 컬러 시스템 테이블

```python
def add_color_section(doc, dna):
    doc.add_heading('1. 컬러 시스템 / Color System', level=1)
    
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Table Grid'
    
    # 헤더
    hdr = table.rows[0].cells
    hdr[0].text = '역할 / Role'
    hdr[1].text = '색상 / Color'
    hdr[2].text = 'HEX'
    hdr[3].text = 'RGB'
    
    colors = dna['colors']
    color_roles = {
        'Primary': colors['primary'],
        'Secondary': colors['secondary'],
        'Accent': colors['accent'],
        'Text Title': colors['text_title'],
        'Text Body': colors['text_body'],
        'Background Light': colors['background_light'],
        'Background Dark': colors['background_dark'],
    }
    
    for role, hex_val in color_roles.items():
        row = table.add_row().cells
        row[0].text = role
        # 색상 셀에 배경색 적용
        _set_cell_bg(row[1], hex_val)
        row[2].text = hex_val.upper()
        r, g, b = tuple(int(hex_val.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        row[3].text = f"R{r} G{g} B{b}"

def _set_cell_bg(cell, hex_color):
    """셀 배경색 설정"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color.lstrip('#').upper())
    tcPr.append(shd)
```

### 2. 타이포그래피 테이블

```python
def add_typography_section(doc, dna):
    doc.add_heading('2. 타이포그래피 / Typography', level=1)
    
    typo = dna['typography']
    doc.add_paragraph(f"한글 폰트: {typo['font_korean']}  |  영문 폰트: {typo['font_english']}")
    
    table = doc.add_table(rows=1, cols=5)
    table.style = 'Table Grid'
    hdr = table.rows[0].cells
    for i, h in enumerate(['레벨', '용도', '크기(pt)', '굵기', '색상']):
        hdr[i].text = h
    
    level_names = {'h1': '제목 H1', 'h2': '제목 H2', 'body': '본문 Body', 'caption': '캡션 Caption'}
    for key, label in level_names.items():
        h = dna['typography']['hierarchy'][key]
        row = table.add_row().cells
        row[0].text = key.upper()
        row[1].text = label
        row[2].text = str(h['size'])
        row[3].text = h['weight']
        row[4].text = h['color']
```

### 3. 레이아웃 가이드 (텍스트 기반 와이어프레임)

```python
def add_layout_section(doc, dna):
    doc.add_heading('3. 레이아웃 가이드 / Layout Guide', level=1)
    
    layout = dna['layout']
    doc.add_paragraph(f"슬라이드 크기: {layout['slide_size']}")
    doc.add_paragraph(
        f"여백: 상 {layout['margin_top_cm']}cm / "
        f"하 {layout['margin_bottom_cm']}cm / "
        f"좌 {layout['margin_left_cm']}cm / "
        f"우 {layout['margin_right_cm']}cm"
    )
    doc.add_paragraph(f"헤더 높이: {layout['header_height_cm']}cm")
    doc.add_paragraph(f"로고 위치: {layout['logo_position']}")
    doc.add_paragraph(f"페이지 번호: {layout['page_number_position']}")
```

### 4. DO / DON'T 섹션

```python
def add_do_dont_section(doc, dna):
    doc.add_heading("6. DO / DON'T", level=1)
    
    dos = [
        "컬러 팔레트 내 색상만 사용할 것",
        "타이포그래피 계층 구조 준수",
        "슬라이드당 핵심 메시지 1개 원칙",
        "로고는 지정 위치에만 배치",
        "정렬 가이드라인 준수 (마진 이탈 금지)"
    ]
    donts = [
        "팔레트 외 임의 색상 추가 금지",
        "폰트 2종 이상 혼용 금지",
        "텍스트 10줄 이상 단일 슬라이드에 배치 금지",
        "저해상도 이미지 사용 금지 (72dpi 이하)",
        "도형 그림자/워드아트 효과 사용 금지"
    ]
    
    doc.add_heading('✅ DO', level=2)
    for item in dos:
        doc.add_paragraph(item, style='List Bullet')
    
    doc.add_heading('❌ DON\'T', level=2)
    for item in donts:
        doc.add_paragraph(item, style='List Bullet')
```

---

## 저장

```python
output_path = "/mnt/user-data/outputs/style-guide.docx"
doc.save(output_path)
print(f"스타일 가이드 저장 완료: {output_path}")
```
