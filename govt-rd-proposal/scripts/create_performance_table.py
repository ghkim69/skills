#!/usr/bin/env python3
"""
별첨 8: 성과지표 및 목표치 자동 생성 스크립트 v2

[별첨 8] 성과지표 및 목표치 PDF 서식 기준으로 정확하게 구현.
- 작성요령 없음 (제출 서식 그대로)
- DOCX + XLSX 동시 출력
- 양적 성과지표는 연구개발성과물(rd_output) 단위로 병합 표시

==========================================================
사용법 (Claude가 사용하는 방법):

    import sys
    sys.path.insert(0, '<skill>/scripts')
    from create_performance_table import generate_both

    results = generate_both(project_data, output_dir='/path/to/outputs')
    # returns {'docx': '/path/...docx', 'xlsx': '/path/...xlsx'}

==========================================================
project_data 구조:
{
    # 기본 정보 (선택 - 파일명에만 사용)
    'project_name': '과제명',

    # 단계 구성 (기본: 1단계 3년 + n단계 2년)
    'stages': [
        {'label': '1단계', 'years': ['1차년도', '2차년도', '3차년도']},
        {'label': 'n단계', 'years': ['1차년도', 'n차년도']},
    ],

    # 성과지표 행 목록 (final_output → rd_output → indicator 순 입력)
    'rows': [
        {
            # 최종 연구개발성과물 (시스템 단위)
            # - 동일 final_output끼리 자동 병합
            'final_output': 'A\nAI 기반 선박안전 시스템',

            # 연구개발성과물 (부품 또는 요소 단위)
            # - 동일 rd_output끼리 자동 병합
            'rd_output': 'A-1\n실시간 위험탐지 엔진',

            # 질적 성과지표 (① ② ③ 포함)
            'indicator': '① 위험 상황 탐지 정확도',

            # 개발목표치: stages 정의 순서대로 리스트
            # 예) 1단계3년+n단계2년 → 총 5개 값
            'targets': ['-', '85% 이상', '90% 이상', '-', '95% 이상'],

            # 평가기준 (측정산식 등)
            'eval_criteria': '공인시험기관 시험성적서',

            # 설정근거
            'basis': 'IMO 기준 및 선행연구',

            # 가중치 (전체 합 = 100%)
            'weight': '30%',

            # 연구개발기관
            'agency': '(주)해양AI',

            # 연구개발비 (백만원)
            'budget': '500',

            # 양적 성과지표 — rd_output 첫 번째 지표(①)에만 입력, 나머지는 None
            # 같은 rd_output 내 모든 행에 병합 표시됨
            'quant': {
                'patent_apply': 2,
                'patent_register': 1,
                'paper_sci': 1,
                'paper_nonsci': 2,
                'commercialization': 0,
                'prototype': 1,
                'tech_transfer': 0,
                'certification': 0,
            },
        },
        {
            'final_output': 'A\nAI 기반 선박안전 시스템',
            'rd_output': 'A-1\n실시간 위험탐지 엔진',
            'indicator': '② 처리 지연시간',
            'targets': ['-', '500ms 이하', '300ms 이하', '-', '100ms 이하'],
            'eval_criteria': '실험 환경 응답시간 측정',
            'basis': '실시간 안전경보 요구사항',
            'weight': '20%',
            'agency': '(주)해양AI',
            'budget': '300',
            'quant': None,  # ← 같은 rd_output이면 None
        },
        # ... 추가 행
    ],

    # 합계 행 양적 성과지표
    'total_quant': {
        'patent_apply': 5,
        'patent_register': 2,
        'paper_sci': 3,
        'paper_nonsci': 4,
        'commercialization': 1,
        'prototype': 2,
        'tech_transfer': 1,
        'certification': 1,
    },
}
"""

from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os


# ─────────────────────────────────────────────────────────────────────────────
# 상수
# ─────────────────────────────────────────────────────────────────────────────

QUANT_LABELS = [
    ('patent_apply',      '특허: 출원'),
    ('patent_register',   '    등록'),
    ('paper_sci',         '논문(SCI)'),
    ('paper_nonsci',      '논문(비SCI)'),
    ('commercialization', '사업화'),
    ('prototype',         '시제품 제작'),
    ('tech_transfer',     '기술이전'),
    ('certification',     '시험인증'),
]

DEFAULT_STAGES = [
    {'label': '1단계', 'years': ['1차년도', '2차년도', '3차년도']},
    {'label': 'n단계', 'years': ['1차년도', 'n차년도']},
]

# 색상
C_HEADER   = '1F4E79'   # 짙은 네이비 (주 헤더)
C_SUB      = '2E75B6'   # 파란색 (단계 헤더)
C_YEAR     = 'BDD7EE'   # 연한 파란색 (연도 헤더)
C_TOTAL    = 'D9E2F3'   # 합계 행 배경
C_WHITE    = 'FFFFFF'
WHITE_TEXT = (255, 255, 255)


# ─────────────────────────────────────────────────────────────────────────────
# 유틸리티
# ─────────────────────────────────────────────────────────────────────────────

def _quant_text(q: dict) -> str:
    """양적 성과지표 dict → 표시 텍스트"""
    if not q:
        return ''
    parts = []
    for key, label in QUANT_LABELS:
        val = q.get(key, 0)
        parts.append(f'{label}: {val}건')
    return '\n'.join(parts)


def _build_groups(rows: list) -> list:
    """rows 리스트를 final_output → rd_output으로 그룹핑.
    반환값: [(fo_text, [(ro_text, [row, ...]), ...]), ...]
    """
    fo_order, fo_map = [], {}
    for r in rows:
        fo = r['final_output']
        ro = r['rd_output']
        if fo not in fo_map:
            fo_map[fo] = {}
            fo_order.append(fo)
        if ro not in fo_map[fo]:
            fo_map[fo][ro] = []
            fo_map[fo].setdefault('__order__', []).append(ro)
        fo_map[fo][ro].append(r)
    result = []
    for fo in fo_order:
        ro_order = fo_map[fo]['__order__']
        ro_list = [(ro, fo_map[fo][ro]) for ro in ro_order]
        result.append((fo, ro_list))
    return result


# ─────────────────────────────────────────────────────────────────────────────
# DOCX 생성
# ─────────────────────────────────────────────────────────────────────────────

def _set_bg(cell, hex_color: str):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), hex_color)
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    tcPr.append(shd)


def _set_valign(cell, val='center'):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    vAlign = OxmlElement('w:vAlign')
    vAlign.set(qn('w:val'), val)
    tcPr.append(vAlign)


def _cell_write(cell, text: str, bold=False, size=7.5,
                color_rgb=None, align='center', bg=None):
    cell.text = ''
    if bg:
        _set_bg(cell, bg)
    _set_valign(cell, 'center')
    para = cell.paragraphs[0]
    para.paragraph_format.space_before = Pt(0)
    para.paragraph_format.space_after = Pt(0)
    para.alignment = {
        'center': WD_ALIGN_PARAGRAPH.CENTER,
        'left':   WD_ALIGN_PARAGRAPH.LEFT,
        'right':  WD_ALIGN_PARAGRAPH.RIGHT,
    }.get(align, WD_ALIGN_PARAGRAPH.CENTER)
    run = para.add_run(text)
    run.font.name = '맑은 고딕'
    run.font.size = Pt(size)
    run.font.bold = bold
    if color_rgb:
        run.font.color.rgb = RGBColor(*color_rgb)


def _set_col_width(cell, dxa: int):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcW = OxmlElement('w:tcW')
    tcW.set(qn('w:w'), str(dxa))
    tcW.set(qn('w:type'), 'dxa')
    tcPr.append(tcW)


def _merge_h(table, row_idx, c1, c2):
    cells = table.rows[row_idx].cells
    cells[c1].merge(cells[c2])
    return cells[c1]


def _merge_v(table, r1, r2, col):
    table.rows[r1].cells[col].merge(table.rows[r2].cells[col])
    return table.rows[r1].cells[col]


class PerformanceDocxCreator:
    """
    별첨 8 DOCX 생성.
    PDF 서식과 동일한 열 구성 및 병합 구조를 구현.
    """

    def __init__(self, output_path: str):
        self.doc = Document()
        self.output_path = output_path
        self._setup_page()

    def _setup_page(self):
        section = self.doc.sections[0]
        section.orientation = 1        # LANDSCAPE
        section.page_width  = Cm(42.0)
        section.page_height = Cm(29.7)
        section.left_margin   = Cm(1.5)
        section.right_margin  = Cm(1.5)
        section.top_margin    = Cm(2.0)
        section.bottom_margin = Cm(2.0)

    def _add_title_block(self):
        # [별첨 8] 레이블
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run('[별첨 8] 성과지표 및 목표치')
        r.font.name = '맑은 고딕'
        r.font.size = Pt(10)
        r.font.bold = True

        # 제목
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run('성과지표 및 목표치(필수 작성)')
        r.font.name = '맑은 고딕'
        r.font.size = Pt(14)
        r.font.bold = True

    def _build_main_table(self, stages, rows, total_quant):
        """메인 표 생성 (헤더 3행 + 데이터 행 + 계 행)"""
        year_cols = [y for s in stages for y in s['years']]
        n_year = len(year_cols)

        # 총 열 수:
        # 0: 최종성과물  1: 연구개발성과물  2: 질적성과지표
        # 3..3+n_year-1: 개발목표치(연도별)
        # 3+n_year: 평가기준  +1: 설정근거  +2: 가중치  +3: 연구개발기관  +4: 연구개발비
        # 3+n_year+5: 양적성과지표
        N = 3 + n_year + 6   # 총 열 수
        T_END = 3 + n_year - 1   # 마지막 목표치 열
        R_START = T_END + 1      # 평가기준 시작 열
        Q_COL = N - 1            # 양적 성과지표 열

        groups = _build_groups(rows)
        n_data_rows = len(rows)

        # 헤더 3행 + 데이터 + 계
        table = self.doc.add_table(rows=3 + n_data_rows + 1, cols=N)
        table.style = 'Table Grid'

        # ── 헤더 행 0 ─────────────────────────────────────────────────────────
        h0_fixed = [
            (0, '최종 연구개발성과물\n(시스템 단위)'),
            (1, '연구개발성과물\n(부품 또는 요소 단위)'),
            (2, '질적 성과지표'),
        ]
        for ci, label in h0_fixed:
            _merge_v(table, 0, 1, ci)   # 2행 병합
            c = table.rows[0].cells[ci]
            _cell_write(c, label, bold=True, size=7.5, color_rgb=WHITE_TEXT, bg=C_HEADER)

        # 개발목표치 가로 병합 (2행 걸쳐)
        _merge_h(table, 0, 3, T_END)
        c = table.rows[0].cells[3]
        _cell_write(c, '개발목표치', bold=True, size=8, color_rgb=WHITE_TEXT, bg=C_SUB)

        # 우측 고정 헤더 (2행 병합)
        right_labels = ['평가기준\n(측정산식 등)', '설정근거', '가중치', '연구개발\n기관', '연구개발비\n(백만원)', '양적 성과지표\n목표치']
        for i, label in enumerate(right_labels):
            ci = R_START + i
            _merge_v(table, 0, 1, ci)
            c = table.rows[0].cells[ci]
            _cell_write(c, label, bold=True, size=7.5, color_rgb=WHITE_TEXT, bg=C_HEADER)

        # ── 헤더 행 1: 단계 ───────────────────────────────────────────────────
        col_ptr = 3
        for stage in stages:
            n_y = len(stage['years'])
            end = col_ptr + n_y - 1
            c = _merge_h(table, 1, col_ptr, end) if n_y > 1 else table.rows[1].cells[col_ptr]
            _cell_write(c, stage['label'], bold=True, size=8, color_rgb=WHITE_TEXT, bg=C_SUB)
            col_ptr += n_y

        # ── 헤더 행 2 = 행 1의 아래줄이지만, 우리는 행 1을 단계, 행 2를 연도로 사용
        # 실제론 3행짜리 헤더: [주헤더] [단계] [연도]
        # → 행 0, 1, 2 를 헤더로 쓰고 데이터는 행 3부터
        # 행 1이 단계, 행 2가 연도
        col_ptr = 3
        for stage in stages:
            for year in stage['years']:
                c = table.rows[2].cells[col_ptr]
                _cell_write(c, year, bold=True, size=7.5, bg=C_YEAR)
                col_ptr += 1

        # ── 데이터 행 ─────────────────────────────────────────────────────────
        data_row = 3
        for fo_text, ro_list in groups:
            fo_count = sum(len(ro_rows) for _, ro_rows in ro_list)

            # 최종성과물 세로 병합
            if fo_count > 1:
                _merge_v(table, data_row, data_row + fo_count - 1, 0)
            c = table.rows[data_row].cells[0]
            _cell_write(c, fo_text, size=7.5, align='left')

            for ro_text, ro_rows in ro_list:
                n_ro = len(ro_rows)

                # 연구개발성과물 세로 병합
                if n_ro > 1:
                    _merge_v(table, data_row, data_row + n_ro - 1, 1)
                c = table.rows[data_row].cells[1]
                _cell_write(c, ro_text, size=7.5, align='left')

                # 양적 성과지표 세로 병합 (rd_output 전체)
                first_quant = next((r.get('quant') for r in ro_rows if r.get('quant')), None)
                if n_ro > 1:
                    _merge_v(table, data_row, data_row + n_ro - 1, Q_COL)
                c = table.rows[data_row].cells[Q_COL]
                _cell_write(c, _quant_text(first_quant), size=7, align='left')

                # 각 지표 행
                for row_data in ro_rows:
                    r = table.rows[data_row]

                    _cell_write(r.cells[2], row_data.get('indicator', ''), size=7.5, align='left')

                    for ci_offset, val in enumerate(row_data.get('targets', [])):
                        if ci_offset < n_year:
                            _cell_write(r.cells[3 + ci_offset], val, size=7.5)

                    _cell_write(r.cells[R_START],   row_data.get('eval_criteria', ''), size=7, align='left')
                    _cell_write(r.cells[R_START+1], row_data.get('basis', ''),         size=7, align='left')
                    _cell_write(r.cells[R_START+2], row_data.get('weight', ''),        size=7.5)
                    _cell_write(r.cells[R_START+3], row_data.get('agency', ''),        size=7.5)
                    _cell_write(r.cells[R_START+4], row_data.get('budget', ''),        size=7.5)

                    data_row += 1

        # ── 계 행 ─────────────────────────────────────────────────────────────
        total_row_idx = 3 + n_data_rows
        tr = table.rows[total_row_idx]

        # "계" 텍스트: 0~R_START+1 병합
        _merge_h(table, total_row_idx, 0, R_START + 1)
        c = tr.cells[0]
        _cell_write(c, '계', bold=True, size=9, bg=C_TOTAL)

        _cell_write(tr.cells[R_START+2], '100%', bold=True, size=8, bg=C_TOTAL)
        _cell_write(tr.cells[R_START+3], '-',    bold=True, size=8, bg=C_TOTAL)
        _cell_write(tr.cells[R_START+4], '-',    bold=True, size=8, bg=C_TOTAL)
        _cell_write(tr.cells[Q_COL], _quant_text(total_quant), size=7, align='left', bg=C_TOTAL)

        # ── 열 너비 ───────────────────────────────────────────────────────────
        # 총 가용 폭: A4 Landscape 42cm − 좌우여백 3cm = 39cm = 22,140 DXA
        widths = (
            [1700, 1700, 2000]           # 최종성과물, 연구개발성과물, 질적지표
            + [850] * n_year             # 개발목표치 연도별
            + [1700, 1500, 700, 1200, 900, 2000]  # 평가기준, 설정근거, 가중치, 기관, 예산, 양적
        )
        for row in table.rows:
            for ci, w in enumerate(widths):
                if ci < len(row.cells):
                    _set_col_width(row.cells[ci], w)

    def generate(self, project_data: dict) -> str:
        stages = project_data.get('stages', DEFAULT_STAGES)
        rows   = project_data.get('rows', [])
        tq     = project_data.get('total_quant', {})

        self._add_title_block()
        self._build_main_table(stages, rows, tq)

        self.doc.save(self.output_path)
        return os.path.abspath(self.output_path)


# ─────────────────────────────────────────────────────────────────────────────
# XLSX 생성
# ─────────────────────────────────────────────────────────────────────────────

def _xlsx_create(project_data: dict, output_path: str) -> str:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import (PatternFill, Font, Alignment,
                                      Border, Side, numbers)
        from openpyxl.utils import get_column_letter
    except ImportError:
        import subprocess, sys
        subprocess.check_call([sys.executable, '-m', 'pip', 'install',
                               'openpyxl', '--break-system-packages', '-q'])
        from openpyxl import Workbook
        from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

    stages     = project_data.get('stages', DEFAULT_STAGES)
    rows       = project_data.get('rows', [])
    tq         = project_data.get('total_quant', {})
    year_cols  = [y for s in stages for y in s['years']]
    n_year     = len(year_cols)

    # 열 인덱스 (1-based for openpyxl)
    COL_FO    = 1
    COL_RO    = 2
    COL_IND   = 3
    COL_T1    = 4                         # 첫 번째 연도 목표치
    COL_TN    = 3 + n_year               # 마지막 연도 목표치
    COL_EVAL  = COL_TN + 1
    COL_BASIS = COL_TN + 2
    COL_WT    = COL_TN + 3
    COL_AGN   = COL_TN + 4
    COL_BUD   = COL_TN + 5
    COL_QUANT = COL_TN + 6
    N_COLS    = COL_QUANT

    # 스타일 헬퍼
    def fill(hex_color):
        return PatternFill('solid', fgColor=hex_color)

    def font(bold=False, size=9, color='000000'):
        return Font(name='맑은 고딕', bold=bold, size=size, color=color)

    def align(h='center', v='center', wrap=True):
        return Alignment(horizontal=h, vertical=v, wrap_text=wrap)

    thin = Side(style='thin')
    border_all = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_cell(cell, bg=None, bold=False, sz=9, color='000000',
                   h='center', v='center'):
        if bg:
            cell.fill = fill(bg)
        cell.font   = font(bold, sz, color)
        cell.alignment = align(h, v)
        cell.border = border_all

    wb = Workbook()
    ws = wb.active
    ws.title = '성과지표및목표치'

    # ── 제목 ─────────────────────────────────────────────────────────────────
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=N_COLS)
    c = ws.cell(1, 1, '[별첨 8] 성과지표 및 목표치(필수 작성)')
    c.font = Font(name='맑은 고딕', bold=True, size=13)
    c.alignment = align('center', 'center')
    ws.row_dimensions[1].height = 22

    # ── 헤더 행 2: 주 헤더 ───────────────────────────────────────────────────
    HR1, HR2, HR3 = 2, 3, 4   # 엑셀 행 번호

    # 2행~3행 병합 고정 헤더
    fixed_cols = [
        (COL_FO,    '최종 연구개발성과물\n(시스템 단위)'),
        (COL_RO,    '연구개발성과물\n(부품 또는 요소 단위)'),
        (COL_IND,   '질적 성과지표'),
        (COL_EVAL,  '평가기준\n(측정산식 등)'),
        (COL_BASIS, '설정근거'),
        (COL_WT,    '가중치'),
        (COL_AGN,   '연구개발기관'),
        (COL_BUD,   '연구개발비\n(백만원)'),
        (COL_QUANT, '양적 성과지표\n목표치'),
    ]
    for ci, label in fixed_cols:
        ws.merge_cells(start_row=HR1, start_column=ci, end_row=HR2, end_column=ci)
        c = ws.cell(HR1, ci, label)
        style_cell(c, bg=C_HEADER, bold=True, sz=9, color='FFFFFF')

    # 개발목표치: 2행 병합 (가로)
    ws.merge_cells(start_row=HR1, start_column=COL_T1, end_row=HR1, end_column=COL_TN)
    c = ws.cell(HR1, COL_T1, '개발목표치')
    style_cell(c, bg=C_SUB, bold=True, sz=9, color='FFFFFF')

    # ── 헤더 행 3: 단계 ──────────────────────────────────────────────────────
    col_ptr = COL_T1
    for stage in stages:
        n_y = len(stage['years'])
        end = col_ptr + n_y - 1
        ws.merge_cells(start_row=HR2, start_column=col_ptr, end_row=HR2, end_column=end)
        c = ws.cell(HR2, col_ptr, stage['label'])
        style_cell(c, bg=C_SUB, bold=True, sz=9, color='FFFFFF')
        col_ptr += n_y

    # ── 헤더 행 4: 연도 ──────────────────────────────────────────────────────
    col_ptr = COL_T1
    for stage in stages:
        for year in stage['years']:
            c = ws.cell(HR3, col_ptr, year)
            style_cell(c, bg=C_YEAR, bold=True, sz=8)
            col_ptr += 1
    # 연도 행의 고정 열은 비어있음(이미 위에서 병합됨)

    for ri in [HR1, HR2, HR3]:
        ws.row_dimensions[ri].height = 22

    # ── 데이터 행 ─────────────────────────────────────────────────────────────
    groups = _build_groups(rows)
    data_start = HR3 + 1
    cur_row = data_start

    for fo_text, ro_list in groups:
        fo_count = sum(len(ro_rows) for _, ro_rows in ro_list)
        fo_start = cur_row

        for ro_text, ro_rows in ro_list:
            n_ro = len(ro_rows)
            ro_start = cur_row
            first_quant = next((r.get('quant') for r in ro_rows if r.get('quant')), None)

            for row_data in ro_rows:
                # 질적 지표
                c = ws.cell(cur_row, COL_IND, row_data.get('indicator', ''))
                style_cell(c, h='left', sz=8)

                # 개발목표치
                for ti, val in enumerate(row_data.get('targets', [])):
                    if ti < n_year:
                        c = ws.cell(cur_row, COL_T1 + ti, val)
                        style_cell(c, sz=8)

                c = ws.cell(cur_row, COL_EVAL,  row_data.get('eval_criteria', ''))
                style_cell(c, h='left', sz=8)
                c = ws.cell(cur_row, COL_BASIS, row_data.get('basis', ''))
                style_cell(c, h='left', sz=8)
                c = ws.cell(cur_row, COL_WT,    row_data.get('weight', ''))
                style_cell(c, sz=8)
                c = ws.cell(cur_row, COL_AGN,   row_data.get('agency', ''))
                style_cell(c, sz=8)
                c = ws.cell(cur_row, COL_BUD,   row_data.get('budget', ''))
                style_cell(c, sz=8)

                ws.row_dimensions[cur_row].height = 30
                cur_row += 1

            # 연구개발성과물 병합
            if n_ro > 1:
                ws.merge_cells(start_row=ro_start, start_column=COL_RO,
                               end_row=ro_start + n_ro - 1, end_column=COL_RO)
            c = ws.cell(ro_start, COL_RO, ro_text)
            style_cell(c, h='left', sz=8)

            # 양적 성과지표 병합
            if n_ro > 1:
                ws.merge_cells(start_row=ro_start, start_column=COL_QUANT,
                               end_row=ro_start + n_ro - 1, end_column=COL_QUANT)
            c = ws.cell(ro_start, COL_QUANT, _quant_text(first_quant))
            style_cell(c, h='left', sz=7.5)

        # 최종성과물 병합
        if fo_count > 1:
            ws.merge_cells(start_row=fo_start, start_column=COL_FO,
                           end_row=fo_start + fo_count - 1, end_column=COL_FO)
        c = ws.cell(fo_start, COL_FO, fo_text)
        style_cell(c, h='left', sz=8)

    # ── 계 행 ─────────────────────────────────────────────────────────────────
    total_row = cur_row
    ws.merge_cells(start_row=total_row, start_column=COL_FO,
                   end_row=total_row, end_column=COL_BASIS)
    c = ws.cell(total_row, COL_FO, '계')
    style_cell(c, bg=C_TOTAL, bold=True, sz=9)

    c = ws.cell(total_row, COL_WT,    '100%')
    style_cell(c, bg=C_TOTAL, bold=True, sz=9)
    c = ws.cell(total_row, COL_AGN,   '-')
    style_cell(c, bg=C_TOTAL, bold=True, sz=9)
    c = ws.cell(total_row, COL_BUD,   '-')
    style_cell(c, bg=C_TOTAL, bold=True, sz=9)
    c = ws.cell(total_row, COL_QUANT, _quant_text(tq))
    style_cell(c, bg=C_TOTAL, h='left', sz=7.5)
    ws.row_dimensions[total_row].height = 80

    # ── 열 너비 ───────────────────────────────────────────────────────────────
    col_widths = (
        [18, 18, 22]                # 최종, 연구개발, 질적
        + [10] * n_year             # 연도별
        + [20, 18, 8, 14, 10, 24]  # 평가기준, 설정근거, 가중치, 기관, 예산, 양적
    )
    for ci, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    # 인쇄 설정 (가로)
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.paperSize   = 9    # A4

    wb.save(output_path)
    return os.path.abspath(output_path)


# ─────────────────────────────────────────────────────────────────────────────
# 퍼블릭 API
# ─────────────────────────────────────────────────────────────────────────────

def generate_both(project_data: dict, output_dir: str,
                  filename_base: str = '별첨8_성과지표및목표치') -> dict:
    """
    DOCX + XLSX 동시 생성.

    Parameters
    ----------
    project_data : dict
        모듈 최상단 docstring의 구조 참조
    output_dir : str
        출력 폴더 경로
    filename_base : str
        파일명 기본값 (확장자 제외)

    Returns
    -------
    dict : {'docx': str, 'xlsx': str}  — 생성된 파일의 절대 경로
    """
    os.makedirs(output_dir, exist_ok=True)

    docx_path = os.path.join(output_dir, f'{filename_base}.docx')
    xlsx_path = os.path.join(output_dir, f'{filename_base}.xlsx')

    creator = PerformanceDocxCreator(docx_path)
    creator.generate(project_data)

    _xlsx_create(project_data, xlsx_path)

    return {'docx': os.path.abspath(docx_path),
            'xlsx': os.path.abspath(xlsx_path)}


# ─────────────────────────────────────────────────────────────────────────────
# 샘플 (테스트용)
# ─────────────────────────────────────────────────────────────────────────────

SAMPLE_DATA = {
    'project_name': '소형선박 해양사고 방지를 위한 SMV기반 통합안전 Edge AI 플랫폼 개발',
    'stages': [
        {'label': '1단계', 'years': ['1차년도', '2차년도', '3차년도']},
        {'label': 'n단계', 'years': ['1차년도', 'n차년도']},
    ],
    'rows': [
        # ── A / A-1 ──────────────────────────────
        {
            'final_output': 'A\nEdge AI 통합 플랫폼',
            'rd_output':    'A-1\n실시간 위험탐지 엔진',
            'indicator':    '① 위험 상황 탐지 정확도',
            'targets':      ['-', '80% 이상', '85% 이상', '90% 이상', '95% 이상'],
            'eval_criteria': '공인기관 시험성적서',
            'basis':         'IMO 기준 및 선행연구 결과',
            'weight':        '30%',
            'agency':        '(주)해양AI',
            'budget':        '500',
            'quant': {
                'patent_apply': 2, 'patent_register': 1,
                'paper_sci': 1,    'paper_nonsci': 2,
                'commercialization': 0, 'prototype': 1,
                'tech_transfer': 0,    'certification': 0,
            },
        },
        {
            'final_output': 'A\nEdge AI 통합 플랫폼',
            'rd_output':    'A-1\n실시간 위험탐지 엔진',
            'indicator':    '② 처리 지연시간',
            'targets':      ['-', '500ms', '300ms', '200ms', '100ms'],
            'eval_criteria': '실험 환경 응답시간 측정',
            'basis':         '실시간 경보 요구사항',
            'weight':        '20%',
            'agency':        '(주)해양AI',
            'budget':        '300',
            'quant': None,
        },
        # ── A / A-2 ──────────────────────────────
        {
            'final_output': 'A\nEdge AI 통합 플랫폼',
            'rd_output':    'A-2\nEdge AI 처리 모듈',
            'indicator':    '① 모델 경량화율',
            'targets':      ['-', '30%', '50%', '60%', '70%'],
            'eval_criteria': '압축 전후 파라미터 비율',
            'basis':         'Edge 디바이스 메모리 제약',
            'weight':        '15%',
            'agency':        '(주)해양AI',
            'budget':        '200',
            'quant': {
                'patent_apply': 1, 'patent_register': 0,
                'paper_sci': 1,    'paper_nonsci': 1,
                'commercialization': 0, 'prototype': 0,
                'tech_transfer': 0,    'certification': 0,
            },
        },
        # ── B / B-1 ──────────────────────────────
        {
            'final_output': 'B\n통합 모니터링 대시보드',
            'rd_output':    'B-1\n선박 상태 모니터링 시스템',
            'indicator':    '① 시스템 가용성',
            'targets':      ['-', '99%', '99.5%', '99.5%', '99.9%'],
            'eval_criteria': '운영기간 대비 정상작동시간',
            'basis':         '해양안전 기준 요구사항',
            'weight':        '20%',
            'agency':        '(주)해양모니터링',
            'budget':        '350',
            'quant': {
                'patent_apply': 1, 'patent_register': 0,
                'paper_sci': 0,    'paper_nonsci': 1,
                'commercialization': 0, 'prototype': 1,
                'tech_transfer': 0,    'certification': 1,
            },
        },
        # ── C / C-1 ──────────────────────────────
        {
            'final_output': 'C\n현장 실증 시스템',
            'rd_output':    'C-1\n선박 탑재 실증 장비',
            'indicator':    '① UI 사용 편의성 (SUS 점수)',
            'targets':      ['-', '-', 'SUS 70점', 'SUS 75점', 'SUS 80점'],
            'eval_criteria': 'SUS 설문 기반 사용성 평가',
            'basis':         'ISO 9241 사용성 기준',
            'weight':        '15%',
            'agency':        '(주)해양모니터링',
            'budget':        '150',
            'quant': {
                'patent_apply': 0, 'patent_register': 0,
                'paper_sci': 0,    'paper_nonsci': 0,
                'commercialization': 1, 'prototype': 0,
                'tech_transfer': 1,    'certification': 0,
            },
        },
    ],
    'total_quant': {
        'patent_apply': 4,    'patent_register': 1,
        'paper_sci': 2,       'paper_nonsci': 4,
        'commercialization': 1, 'prototype': 2,
        'tech_transfer': 1,   'certification': 1,
    },
}


def create_sample(output_dir: str = None) -> dict:
    """샘플 데이터로 별첨 8 문서 생성 (테스트용)"""
    import tempfile
    output_dir = output_dir or tempfile.gettempdir()
    return generate_both(SAMPLE_DATA, output_dir)


if __name__ == '__main__':
    results = create_sample('/tmp/test_output')
    for k, v in results.items():
        print(f'[{k.upper()}] {v}')
