#!/usr/bin/env python3
"""
SVG 영문 → 한글 번역기

사용법:
    python translate_svg.py <input.svg> <output.svg> <translations.json>

translations.json 예시:
{
    "Hello World": "안녕하세요",
    "Submit": "제출",
    "Cancel": "취소"
}
"""

import sys
import json
import re
from lxml import etree


def add_noto_sans_kr_font(root, svg_ns):
    """Noto Sans KR 폰트 스타일을 SVG에 추가"""
    style_content = """
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap');
    text, tspan { font-family: 'Noto Sans KR', sans-serif; }
    """
    
    # defs 요소 찾기 또는 생성
    if svg_ns:
        defs = root.find(f'{{{svg_ns}}}defs')
    else:
        defs = root.find('defs')
    
    if defs is None:
        defs = etree.Element('defs')
        root.insert(0, defs)
    
    # style 요소 추가
    style_elem = etree.SubElement(defs, 'style')
    style_elem.set('type', 'text/css')
    style_elem.text = style_content
    
    return root


def update_element_style(elem, original_text, translated_text):
    """요소의 스타일을 업데이트하고 텍스트 박스 크기 조정"""
    # font-family 업데이트
    style = elem.get('style', '')
    
    if 'font-family' in style:
        style = re.sub(
            r"font-family:\s*[^;]+",
            "font-family: 'Noto Sans KR', sans-serif",
            style
        )
    else:
        if style and not style.endswith(';'):
            style += ';'
        style += " font-family: 'Noto Sans KR', sans-serif"
    
    elem.set('style', style.strip('; '))
    
    # textLength 조정 (있는 경우)
    if elem.get('textLength'):
        orig_len = len(original_text)
        trans_len = len(translated_text)
        
        # 한글은 영문 대비 약 1.3배 너비 필요
        width_ratio = (trans_len * 1.3) / max(orig_len, 1)
        orig_length = float(elem.get('textLength'))
        new_length = orig_length * width_ratio
        
        elem.set('textLength', str(int(new_length)))
    
    return elem


def translate_svg(input_path, output_path, translations):
    """SVG 파일의 텍스트를 번역"""
    # SVG 파싱
    parser = etree.XMLParser(remove_blank_text=True)
    tree = etree.parse(input_path, parser)
    root = tree.getroot()
    
    # 네임스페이스 처리
    nsmap = root.nsmap
    svg_ns = nsmap.get(None, '')
    
    # Noto Sans KR 폰트 추가
    root = add_noto_sans_kr_font(root, svg_ns)
    
    # 텍스트 요소 순회 및 번역
    translated_count = 0
    skipped_count = 0
    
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
                    # 원본 텍스트의 앞뒤 공백 유지
                    leading_space = len(elem.text) - len(elem.text.lstrip())
                    trailing_space = len(elem.text) - len(elem.text.rstrip())
                    
                    elem.text = (' ' * leading_space) + translated + (' ' * trailing_space)
                    
                    # 스타일 업데이트
                    update_element_style(elem, original, translated)
                    
                    translated_count += 1
                else:
                    skipped_count += 1
    
    # 결과 저장
    tree.write(
        output_path,
        encoding='utf-8',
        xml_declaration=True,
        pretty_print=True
    )
    
    return translated_count, skipped_count


def extract_texts(input_path):
    """SVG 파일에서 모든 텍스트 추출 (번역 매핑 생성용)"""
    parser = etree.XMLParser(remove_blank_text=True)
    tree = etree.parse(input_path, parser)
    root = tree.getroot()
    
    texts = []
    
    for elem in root.iter():
        if not isinstance(elem.tag, str):
            continue
        
        local_name = etree.QName(elem.tag).localname
        
        if local_name in ('text', 'tspan'):
            if elem.text and elem.text.strip():
                text = elem.text.strip()
                if text not in texts:
                    texts.append(text)
    
    return texts


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Translate: python translate_svg.py <input.svg> <output.svg> <translations.json>")
        print("  Extract:   python translate_svg.py --extract <input.svg>")
        sys.exit(1)
    
    # 텍스트 추출 모드
    if sys.argv[1] == '--extract':
        if len(sys.argv) < 3:
            print("Usage: python translate_svg.py --extract <input.svg>")
            sys.exit(1)
        
        input_path = sys.argv[2]
        texts = extract_texts(input_path)
        
        print("Extracted texts:")
        print(json.dumps(texts, ensure_ascii=False, indent=2))
        
        # 템플릿 JSON 생성
        template = {text: "" for text in texts}
        print("\nTranslation template (fill in the values):")
        print(json.dumps(template, ensure_ascii=False, indent=2))
        
        sys.exit(0)
    
    # 번역 모드
    if len(sys.argv) < 4:
        print("Usage: python translate_svg.py <input.svg> <output.svg> <translations.json>")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    translations_path = sys.argv[3]
    
    # 번역 매핑 로드
    with open(translations_path, 'r', encoding='utf-8') as f:
        translations = json.load(f)
    
    # 번역 실행
    translated, skipped = translate_svg(input_path, output_path, translations)
    
    print(f"Translation complete!")
    print(f"  - Translated: {translated} elements")
    print(f"  - Skipped (no translation): {skipped} elements")
    print(f"  - Output: {output_path}")


if __name__ == '__main__':
    main()
