#!/usr/bin/env python3
"""
정부 R&D 개발계획서 워드 문서 생성 스크립트

이 스크립트는 개발계획서 섹션을 워드 문서로 생성합니다.
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import os


class ProposalDocxCreator:
    """개발계획서 워드 문서 생성 클래스"""

    def __init__(self, output_path=None):
        """
        Args:
            output_path: 출력 파일 경로. None이면 자동 생성
        """
        self.doc = Document()
        self.output_path = output_path or "개발계획서.docx"
        self._setup_styles()

    def _setup_styles(self):
        """문서 스타일 설정"""
        # 제목 1 스타일
        if 'Heading 1' in self.doc.styles:
            heading1 = self.doc.styles['Heading 1']
            heading1.font.name = '맑은 고딕'
            heading1.font.size = Pt(16)
            heading1.font.bold = True
            heading1.font.color.rgb = RGBColor(0, 51, 102)  # 진한 파란색

        # 제목 2 스타일
        if 'Heading 2' in self.doc.styles:
            heading2 = self.doc.styles['Heading 2']
            heading2.font.name = '맑은 고딕'
            heading2.font.size = Pt(14)
            heading2.font.bold = True
            heading2.font.color.rgb = RGBColor(0, 102, 153)  # 파란색

        # 본문 스타일
        if 'Normal' in self.doc.styles:
            normal = self.doc.styles['Normal']
            normal.font.name = '맑은 고딕'
            normal.font.size = Pt(11)

    def add_cover_page(self, project_name, agency, year):
        """표지 페이지 추가"""
        # 제목
        title = self.doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title.add_run(project_name)
        title_run.font.size = Pt(20)
        title_run.font.bold = True

        self.doc.add_paragraph()  # 빈 줄

        # 부제
        subtitle = self.doc.add_paragraph()
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle_run = subtitle.add_run("개발계획서")
        subtitle_run.font.size = Pt(18)

        # 여백
        for _ in range(10):
            self.doc.add_paragraph()

        # 기관 정보
        info = self.doc.add_paragraph()
        info.alignment = WD_ALIGN_PARAGRAPH.CENTER
        info_run = info.add_run(f"{agency}\n{year}년")
        info_run.font.size = Pt(14)

        self.doc.add_page_break()

    def add_section_title(self, section_number, section_name):
        """섹션 제목 추가"""
        heading = self.doc.add_heading(f"{section_number}. {section_name}", level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.LEFT

    def add_subsection_title(self, subsection_number, subsection_name):
        """하위 섹션 제목 추가"""
        heading = self.doc.add_heading(f"{subsection_number}. {subsection_name}", level=2)
        heading.alignment = WD_ALIGN_PARAGRAPH.LEFT

    def add_paragraph(self, text, bold=False, alignment='left'):
        """본문 단락 추가"""
        p = self.doc.add_paragraph()
        if alignment == 'center':
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif alignment == 'right':
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

        run = p.add_run(text)
        if bold:
            run.font.bold = True
        return p

    def add_bullet_list(self, items):
        """글머리 기호 목록 추가"""
        for item in items:
            p = self.doc.add_paragraph(item, style='List Bullet')

    def add_numbered_list(self, items):
        """번호 목록 추가"""
        for item in items:
            p = self.doc.add_paragraph(item, style='List Number')

    def add_table(self, data, headers=None, col_widths=None):
        """표 추가

        Args:
            data: 2차원 리스트 [[row1], [row2], ...]
            headers: 헤더 리스트 (optional)
            col_widths: 열 너비 리스트 in inches (optional)
        """
        rows = len(data) + (1 if headers else 0)
        cols = len(data[0]) if data else len(headers)

        table = self.doc.add_table(rows=rows, cols=cols)
        table.style = 'Light Grid Accent 1'

        # 헤더 추가
        if headers:
            header_cells = table.rows[0].cells
            for i, header in enumerate(headers):
                header_cells[i].text = header
                # 헤더 굵게
                for paragraph in header_cells[i].paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True

        # 데이터 추가
        start_row = 1 if headers else 0
        for i, row_data in enumerate(data):
            row_cells = table.rows[start_row + i].cells
            for j, cell_data in enumerate(row_data):
                row_cells[j].text = str(cell_data)

        # 열 너비 설정
        if col_widths:
            for i, width in enumerate(col_widths):
                for row in table.rows:
                    row.cells[i].width = Inches(width)

        return table

    def add_image(self, image_path, width=None, caption=None):
        """이미지 추가

        Args:
            image_path: 이미지 파일 경로
            width: 이미지 너비 in inches (optional)
            caption: 이미지 캡션 (optional)
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"이미지 파일을 찾을 수 없습니다: {image_path}")

        # 이미지 추가
        if width:
            self.doc.add_picture(image_path, width=Inches(width))
        else:
            self.doc.add_picture(image_path)

        # 캡션 추가
        if caption:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(caption)
            run.font.italic = True
            run.font.size = Pt(10)

    def add_page_break(self):
        """페이지 나누기"""
        self.doc.add_page_break()

    def save(self, output_path=None):
        """문서 저장"""
        save_path = output_path or self.output_path
        self.doc.save(save_path)
        return save_path


def create_sample_document():
    """샘플 문서 생성 예시"""
    creator = ProposalDocxCreator("샘플_개발계획서.docx")

    # 표지
    creator.add_cover_page(
        project_name="소형선박 해양사고 방지를 위한 SMV기반 통합안전 Edge AI 플랫폼 개발",
        agency="해양수산과학기술진흥원",
        year="2025"
    )

    # 섹션 1
    creator.add_section_title("1", "연구개발의 필요성")
    creator.add_subsection_title("1-1", "연구개발의 개요")
    creator.add_paragraph(
        "본 연구는 소형선박의 해양사고를 방지하기 위한 통합안전 시스템을 개발하는 것을 목표로 합니다."
    )

    # 표 예시
    creator.add_paragraph("\n[표 1] 국내외 기술 수준 비교")
    creator.add_table(
        data=[
            ["국내", "70%", "개발 초기 단계"],
            ["해외", "90%", "상용화 단계"]
        ],
        headers=["구분", "기술 수준", "현황"]
    )

    creator.save()
    print(f"샘플 문서가 생성되었습니다: 샘플_개발계획서.docx")


if __name__ == "__main__":
    create_sample_document()
