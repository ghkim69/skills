---
name: svg-translator
description: >
  SVG 파일 내 영문 텍스트를 한글로 번역하는 스킬. 모든 text, tspan 요소의 영문을 한글로 번역하고, 
  폰트를 Noto Sans KR로 교체하며, 텍스트 박스 크기를 자동 조정한다. 
  사용 시점: (1) SVG 번역해줘, SVG 한글로 바꿔줘 요청, (2) 영문 SVG 파일을 첨부하고 한글화 요청, 
  (3) SVG 다이어그램/인포그래픽/차트의 영문 라벨을 한글로 변환, (4) SVG 이미지 현지화(localization) 작업, 
  (5) 영문 SVG를 한국어 버전으로 만들어달라는 모든 요청. 
  SVG 파일이 첨부되고 번역/한글화/현지화 키워드가 있으면 이 스킬을 반드시 사용할 것.
---

# SVG Translator (영문 → 한글)

SVG 파일 내 모든 텍스트 요소를 영문에서 한글로 번역하고, 레이아웃을 자동 조정하는 스킬.

## 핵심 사양

| 항목 | 내용 |
|------|------|
| **번역 대상** | 모든 `<text>`, `<tspan>` 요소 |
| **폰트** | Noto Sans KR (Google Fonts) |
| **레이아웃** | 텍스트 박스 크기 자동 조정 |
| **번역 엔진** | Claude 내장 번역 |

---

## 워크플로우

### Step 1: SVG 파일 로드 및 분석

```bash
# 업로드된 SVG 파일 확인
ls -la /mnt/user-data/uploads/*.svg
```

Python으로 SVG 파싱:

```python
from lxml import etree

def load_svg(filepath):
    """SVG 파일을 로드하고 파싱"""
    parser = etree.XMLParser(remove_blank_text=True)
    tree = etree.parse(filepath, parser)
    return tree
```

### Step 2: 텍스트 요소 추출

```python
def extract_texts(tree):
    """모든 텍스트 요소 추출"""
    root = tree.getroot()
    nsmap = {'svg': 'http://www.w3.org/2000/svg'}
    
    texts = []
    
    # <text> 요소 찾기
    for elem in root.iter():
        local_name = etree.QName(elem.tag).localname if isinstance(elem.tag, str) else None
        if local_name in ('text', 'tspan'):
            if elem.text and elem.text.strip():
                texts.append({
                    'element': elem,
                    'original': elem.text.strip(),
                    'tag': local_name
                })
    
    return texts
```

### Step 3: 번역 수행

Claude 내장 번역을 사용하여 추출된 텍스트를 한글로 번역:

```python
def translate_texts(texts):
    """
    Claude가 직접 번역 수행
    - 기술 용어는 맥락에 맞게 번역
    - 약어는 유지하거나 괄호로 원문 병기
    - UI 라벨은 간결하게 번역
    """
    translated = []
    for item in texts:
        # Claude가 직접 번역 (이 부분은 Claude가 수동으로 처리)
        translated.append({
            **item,
            'translated': None  # Claude가 채워넣음
        })
    return translated
```

**번역 가이드라인:**
- 기술 용어: 한국 IT 업계 표준 용어 사용
- 약어 (API, DB 등): 원문 유지 또는 `API(응용 프로그램 인터페이스)` 형식
- UI 라벨: 간결하고 명확하게 (예: "Submit" → "제출", "Cancel" → "취소")
- 제목/헤더: 자연스러운 한국어 어순으로

### Step 4: 폰트 교체 및 스타일 조정

```python
def update_font_and_style(tree):
    """폰트를 Noto Sans KR로 교체하고 스타일 조정"""
    root = tree.getroot()
    
    # SVG에 Google Fonts 링크 추가 (defs 섹션)
    nsmap = root.nsmap
    svg_ns = nsmap.get(None, 'http://www.w3.org/2000/svg')
    
    # style 요소 추가
    style_content = """
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap');
    text, tspan {
        font-family: 'Noto Sans KR', sans-serif;
    }
    """
    
    # defs 요소 찾거나 생성
    defs = root.find(f'{{{svg_ns}}}defs') if svg_ns else root.find('defs')
    if defs is None:
        defs = etree.Element('defs')
        root.insert(0, defs)
    
    style_elem = etree.SubElement(defs, 'style')
    style_elem.set('type', 'text/css')
    style_elem.text = style_content
    
    return tree
```

### Step 5: 텍스트 박스 크기 조정

```python
def adjust_text_box(elem, original_text, translated_text):
    """
    한글 텍스트에 맞게 텍스트 박스 크기 조정
    
    조정 규칙:
    - 한글은 영문보다 평균 1.2~1.5배 너비 필요
    - font-size 유지, 필요시 textLength 조정
    """
    # 기존 font-size 확인
    style = elem.get('style', '')
    font_size = None
    
    if 'font-size' in style:
        import re
        match = re.search(r'font-size:\s*(\d+(?:\.\d+)?)', style)
        if match:
            font_size = float(match.group(1))
    
    # 글자 수 비율로 너비 조정 계산
    orig_len = len(original_text)
    trans_len = len(translated_text)
    
    # 한글 문자 비율 추정 (한글은 영문 대비 약 1.5배 너비)
    width_ratio = (trans_len * 1.3) / max(orig_len, 1)
    
    # textLength 속성이 있으면 조정
    if elem.get('textLength'):
        orig_length = float(elem.get('textLength'))
        new_length = orig_length * width_ratio
        elem.set('textLength', str(int(new_length)))
    
    return elem
```

### Step 6: 번역된 SVG 저장

```python
def save_svg(tree, output_path):
    """번역된 SVG 파일 저장"""
    tree.write(
        output_path,
        encoding='utf-8',
        xml_declaration=True,
        pretty_print=True
    )
```

---

## 전체 실행 스크립트

`scripts/translate_svg.py` 참조:

```python
#!/usr/bin/env python3
"""
SVG 영문 → 한글 번역기
사용법: python translate_svg.py <input.svg> <output.svg> <translations.json>
"""

import sys
import json
from lxml import etree

def main():
    if len(sys.argv) < 4:
        print("Usage: python translate_svg.py <input.svg> <output.svg> <translations.json>")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    translations_path = sys.argv[3]
    
    # 번역 매핑 로드
    with open(translations_path, 'r', encoding='utf-8') as f:
        translations = json.load(f)
    
    # SVG 로드
    parser = etree.XMLParser(remove_blank_text=True)
    tree = etree.parse(input_path, parser)
    root = tree.getroot()
    
    # 네임스페이스 처리
    nsmap = root.nsmap
    svg_ns = nsmap.get(None, '')
    
    # Google Fonts 스타일 추가
    style_content = """
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap');
    text, tspan { font-family: 'Noto Sans KR', sans-serif; }
    """
    
    # defs 찾거나 생성
    if svg_ns:
        defs = root.find(f'{{{svg_ns}}}defs')
    else:
        defs = root.find('defs')
    
    if defs is None:
        defs = etree.Element('defs')
        root.insert(0, defs)
    
    style_elem = etree.SubElement(defs, 'style')
    style_elem.set('type', 'text/css')
    style_elem.text = style_content
    
    # 텍스트 요소 번역
    for elem in root.iter():
        if not isinstance(elem.tag, str):
            continue
        local_name = etree.QName(elem.tag).localname
        if local_name in ('text', 'tspan'):
            if elem.text and elem.text.strip():
                original = elem.text.strip()
                if original in translations:
                    translated = translations[original]
                    
                    # 텍스트 교체
                    elem.text = translated
                    
                    # font-family 업데이트
                    style = elem.get('style', '')
                    if 'font-family' in style:
                        import re
                        style = re.sub(
                            r"font-family:\s*[^;]+",
                            "font-family: 'Noto Sans KR', sans-serif",
                            style
                        )
                    else:
                        style += "; font-family: 'Noto Sans KR', sans-serif"
                    elem.set('style', style.strip('; '))
                    
                    # textLength 조정 (있는 경우)
                    if elem.get('textLength'):
                        orig_len = len(original)
                        trans_len = len(translated)
                        width_ratio = (trans_len * 1.3) / max(orig_len, 1)
                        orig_length = float(elem.get('textLength'))
                        elem.set('textLength', str(int(orig_length * width_ratio)))
    
    # 저장
    tree.write(output_path, encoding='utf-8', xml_declaration=True, pretty_print=True)
    print(f"Translated SVG saved to: {output_path}")

if __name__ == '__main__':
    main()
```

---

## 사용 예시

### 입력 (영문 SVG)
```xml
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200">
  <text x="50" y="50" font-size="24">Hello World</text>
  <text x="50" y="100" font-size="16">Click to Submit</text>
</svg>
```

### 출력 (한글 SVG)
```xml
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200">
  <defs>
    <style type="text/css">
      @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap');
      text, tspan { font-family: 'Noto Sans KR', sans-serif; }
    </style>
  </defs>
  <text x="50" y="50" font-size="24" style="font-family: 'Noto Sans KR', sans-serif">안녕하세요</text>
  <text x="50" y="100" font-size="16" style="font-family: 'Noto Sans KR', sans-serif">제출하기</text>
</svg>
```

---

## 주의사항

1. **임베디드 폰트**: 원본 SVG에 임베디드 폰트가 있으면 제거하고 Noto Sans KR로 대체
2. **복잡한 레이아웃**: `<textPath>` 등 복잡한 텍스트 배치는 수동 검토 권장
3. **숫자/기호**: 숫자, 특수기호, 약어(API, DB 등)는 맥락에 따라 유지
4. **이미지 내 텍스트**: `<image>` 태그 내 래스터 이미지의 텍스트는 번역 불가

---

## 체크리스트

- [ ] 모든 `<text>`, `<tspan>` 요소 추출 완료
- [ ] 번역 품질 검토 (기술 용어, 맥락)
- [ ] Noto Sans KR 폰트 적용 확인
- [ ] 텍스트 박스 크기 조정 확인
- [ ] 최종 SVG 렌더링 테스트
