#!/usr/bin/env python3
"""
정부 R&D 개발계획서 차트/그래프 생성 스크립트

이 스크립트는 개발계획서에 필요한 다양한 차트와 그래프를 생성합니다.
"""

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
from matplotlib import rc
import os


# 한글 폰트 설정
def set_korean_font():
    """한글 폰트 설정"""
    # Linux 환경에서 사용 가능한 한글 폰트 찾기
    font_list = fm.findSystemFonts(fontpaths=None, fontext='ttf')
    korean_fonts = ['NanumGothic', 'NanumBarunGothic', 'Malgun Gothic', 'AppleGothic']

    for font_name in korean_fonts:
        for font_path in font_list:
            if font_name.lower() in font_path.lower():
                font = fm.FontProperties(fname=font_path)
                plt.rcParams['font.family'] = font.get_name()
                plt.rcParams['axes.unicode_minus'] = False
                return

    # 폰트를 찾지 못한 경우 DejaVu Sans 사용
    plt.rcParams['font.family'] = 'DejaVu Sans'
    plt.rcParams['axes.unicode_minus'] = False


set_korean_font()


class ChartCreator:
    """차트 생성 클래스"""

    def __init__(self, output_dir="charts"):
        """
        Args:
            output_dir: 차트 저장 디렉토리
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def create_market_growth_chart(self, years, market_size, output_name="market_growth.png"):
        """시장 규모 성장 추이 차트"""
        fig, ax = plt.subplots(figsize=(10, 6))

        ax.plot(years, market_size, marker='o', linewidth=2, markersize=8, color='#0066cc')
        ax.fill_between(years, market_size, alpha=0.3, color='#0066cc')

        ax.set_xlabel('Year', fontsize=12, fontweight='bold')
        ax.set_ylabel('Market Size (Billion KRW)', fontsize=12, fontweight='bold')
        ax.set_title('Market Growth Trend', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)

        # 값 표시
        for i, (year, size) in enumerate(zip(years, market_size)):
            ax.text(year, size, f'{size}B', ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        output_path = os.path.join(self.output_dir, output_name)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return output_path

    def create_comparison_bar_chart(self, categories, our_tech, competitor_a, competitor_b,
                                   output_name="comparison.png"):
        """경쟁사 비교 막대 차트"""
        fig, ax = plt.subplots(figsize=(10, 6))

        x = np.arange(len(categories))
        width = 0.25

        bars1 = ax.bar(x - width, our_tech, width, label='Our Tech', color='#2ecc71')
        bars2 = ax.bar(x, competitor_a, width, label='Competitor A', color='#95a5a6')
        bars3 = ax.bar(x + width, competitor_b, width, label='Competitor B', color='#bdc3c7')

        ax.set_xlabel('Category', fontsize=12, fontweight='bold')
        ax.set_ylabel('Performance (%)', fontsize=12, fontweight='bold')
        ax.set_title('Technology Comparison', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(categories)
        ax.legend()
        ax.grid(True, axis='y', alpha=0.3)

        # 값 표시
        for bars in [bars1, bars2, bars3]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.0f}%', ha='center', va='bottom', fontsize=9)

        plt.tight_layout()
        output_path = os.path.join(self.output_dir, output_name)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return output_path

    def create_pie_chart(self, labels, sizes, output_name="market_share.png"):
        """시장 점유율 파이 차트"""
        fig, ax = plt.subplots(figsize=(8, 8))

        colors = ['#3498db', '#e74c3c', '#f39c12', '#2ecc71', '#9b59b6']
        explode = [0.1 if i == 0 else 0 for i in range(len(sizes))]

        wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels, colors=colors,
                                          autopct='%1.1f%%', startangle=90,
                                          textprops={'fontsize': 11})

        # 퍼센트 텍스트 스타일
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')

        ax.set_title('Market Share Distribution', fontsize=14, fontweight='bold', pad=20)

        plt.tight_layout()
        output_path = os.path.join(self.output_dir, output_name)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return output_path

    def create_radar_chart(self, categories, our_values, competitor_values,
                          output_name="radar_comparison.png"):
        """레이더 차트 (기술 수준 비교)"""
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='polar'))

        # 각도 계산
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        our_values = our_values + our_values[:1]
        competitor_values = competitor_values + competitor_values[:1]
        angles += angles[:1]

        # 플롯
        ax.plot(angles, our_values, 'o-', linewidth=2, label='Our Tech', color='#2ecc71')
        ax.fill(angles, our_values, alpha=0.25, color='#2ecc71')
        ax.plot(angles, competitor_values, 'o-', linewidth=2, label='Competitor', color='#e74c3c')
        ax.fill(angles, competitor_values, alpha=0.25, color='#e74c3c')

        # 카테고리 레이블
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories)
        ax.set_ylim(0, 100)
        ax.set_yticks([20, 40, 60, 80, 100])
        ax.set_yticklabels(['20', '40', '60', '80', '100'])
        ax.set_title('Technology Level Comparison', fontsize=14, fontweight='bold', pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
        ax.grid(True)

        plt.tight_layout()
        output_path = os.path.join(self.output_dir, output_name)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return output_path

    def create_gantt_chart(self, tasks, start_months, durations, output_name="gantt.png"):
        """간트 차트"""
        fig, ax = plt.subplots(figsize=(12, 6))

        colors = ['#3498db', '#e74c3c', '#f39c12', '#2ecc71', '#9b59b6']

        for i, (task, start, duration) in enumerate(zip(tasks, start_months, durations)):
            ax.barh(i, duration, left=start, height=0.6,
                   color=colors[i % len(colors)], alpha=0.8)
            ax.text(start + duration/2, i, task, ha='center', va='center',
                   fontsize=10, fontweight='bold', color='white')

        ax.set_xlabel('Month', fontsize=12, fontweight='bold')
        ax.set_ylabel('Task', fontsize=12, fontweight='bold')
        ax.set_title('Project Schedule (Gantt Chart)', fontsize=14, fontweight='bold')
        ax.set_yticks(range(len(tasks)))
        ax.set_yticklabels([''] * len(tasks))
        ax.set_xlim(0, max(start_months) + max(durations) + 1)
        ax.grid(True, axis='x', alpha=0.3)

        plt.tight_layout()
        output_path = os.path.join(self.output_dir, output_name)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return output_path

    def create_before_after_chart(self, metrics, before_values, after_values,
                                  output_name="before_after.png"):
        """Before & After 비교 차트"""
        fig, ax = plt.subplots(figsize=(10, 6))

        x = np.arange(len(metrics))
        width = 0.35

        bars1 = ax.bar(x - width/2, before_values, width, label='Before', color='#e74c3c', alpha=0.8)
        bars2 = ax.bar(x + width/2, after_values, width, label='After', color='#2ecc71', alpha=0.8)

        ax.set_xlabel('Metric', fontsize=12, fontweight='bold')
        ax.set_ylabel('Value', fontsize=12, fontweight='bold')
        ax.set_title('Before & After Comparison', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(metrics)
        ax.legend()
        ax.grid(True, axis='y', alpha=0.3)

        # 값 표시
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.1f}', ha='center', va='bottom', fontsize=9)

        plt.tight_layout()
        output_path = os.path.join(self.output_dir, output_name)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return output_path


def create_sample_charts():
    """샘플 차트 생성 예시"""
    creator = ChartCreator(output_dir="/sessions/gracious-bold-volta/sample_charts")

    # 1. 시장 성장 추이
    creator.create_market_growth_chart(
        years=[2022, 2023, 2024, 2025, 2026],
        market_size=[100, 130, 170, 220, 280]
    )

    # 2. 경쟁사 비교
    creator.create_comparison_bar_chart(
        categories=['Accuracy', 'Speed', 'Cost', 'Reliability'],
        our_tech=[92, 95, 85, 90],
        competitor_a=[78, 82, 90, 85],
        competitor_b=[81, 88, 88, 82]
    )

    # 3. 레이더 차트
    creator.create_radar_chart(
        categories=['Tech', 'Quality', 'Price', 'Service', 'Innovation'],
        our_values=[90, 85, 80, 88, 92],
        competitor_values=[75, 80, 85, 78, 70]
    )

    # 4. 간트 차트
    creator.create_gantt_chart(
        tasks=['System Design', 'Prototype Dev', 'Pilot Test', 'Commercialization', 'Market Expansion'],
        start_months=[0, 3, 9, 15, 21],
        durations=[3, 6, 6, 6, 3]
    )

    # 5. Before & After
    creator.create_before_after_chart(
        metrics=['Accuracy (%)', 'Response Time (s)', 'Cost (M KRW)'],
        before_values=[65, 5.2, 80],
        after_values=[92, 0.8, 45]
    )

    print("샘플 차트가 생성되었습니다: /sessions/gracious-bold-volta/sample_charts/")


if __name__ == "__main__":
    create_sample_charts()
