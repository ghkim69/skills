#!/usr/bin/env python3
"""
RPS 의무공급량 계산기

신재생에너지 공급의무자의 연도별 의무공급량을 계산합니다.

공식:
    의무공급량(MWh) = (전년도 총 발전량 - 신재생에너지 발전량) × 당해 연도 의무공급비율

법적 근거:
    - 신에너지 및 재생에너지 개발·이용·보급 촉진법 시행령 별표3
    - 전력시장 운영규칙 (KPX)
"""

# 연도별 의무공급비율 (2023년 4월 개정안 기준)
RPS_RATIOS = {
    2023: 0.130,  # 13.0%
    2024: 0.135,  # 13.5%
    2025: 0.140,  # 14.0%
    2026: 0.150,  # 15.0%
    2027: 0.170,  # 17.0%
    2028: 0.190,  # 19.0%
    2029: 0.220,  # 22.0%
    2030: 0.250,  # 25.0%
}


def calculate_rps_obligation(
    total_generation: float,
    renewable_generation: float,
    year: int
) -> dict:
    """
    RPS 의무공급량 계산

    Args:
        total_generation: 전년도 총 발전량 (MWh)
        renewable_generation: 전년도 신재생에너지 발전량 (MWh)
        year: 당해 연도

    Returns:
        dict: {
            'base_generation': 기준발전량 (MWh),
            'rps_ratio': 의무공급비율,
            'obligation_mwh': 의무공급량 (MWh),
            'obligation_rec': 의무공급량 (REC 수량, 가중치 1.0 기준)
        }

    Example:
        >>> result = calculate_rps_obligation(
        ...     total_generation=10000000,  # 1,000만 MWh
        ...     renewable_generation=500000,  # 50만 MWh
        ...     year=2026
        ... )
        >>> print(f"의무공급량: {result['obligation_mwh']:,.0f} MWh")
        의무공급량: 1,425,000 MWh
    """

    # 의무공급비율 조회
    if year not in RPS_RATIOS:
        raise ValueError(
            f"연도 {year}의 의무공급비율이 정의되지 않았습니다. "
            f"지원 연도: {list(RPS_RATIOS.keys())}"
        )

    rps_ratio = RPS_RATIOS[year]

    # 기준발전량 = 총 발전량 - 신재생에너지 발전량
    base_generation = total_generation - renewable_generation

    if base_generation < 0:
        raise ValueError("신재생에너지 발전량이 총 발전량보다 클 수 없습니다.")

    # 의무공급량 (MWh) = 기준발전량 × 의무공급비율
    obligation_mwh = base_generation * rps_ratio

    # REC 수량 환산 (가중치 1.0 기준)
    # REC 수량 = 발전량(MWh) × 가중치 ÷ 1,000
    obligation_rec = obligation_mwh * 1.0 / 1000

    return {
        'base_generation': base_generation,
        'rps_ratio': rps_ratio,
        'obligation_mwh': obligation_mwh,
        'obligation_rec': obligation_rec,
    }


def main():
    """CLI 실행 예제"""
    import argparse

    parser = argparse.ArgumentParser(description='RPS 의무공급량 계산기')
    parser.add_argument('--total', type=float, required=True,
                        help='전년도 총 발전량 (MWh)')
    parser.add_argument('--renewable', type=float, required=True,
                        help='전년도 신재생에너지 발전량 (MWh)')
    parser.add_argument('--year', type=int, required=True,
                        help='당해 연도')

    args = parser.parse_args()

    result = calculate_rps_obligation(
        total_generation=args.total,
        renewable_generation=args.renewable,
        year=args.year
    )

    print(f"\n{'='*60}")
    print(f"  RPS 의무공급량 계산 결과 ({args.year}년)")
    print(f"{'='*60}")
    print(f"  전년도 총 발전량:           {args.total:>15,.2f} MWh")
    print(f"  신재생에너지 발전량:        {args.renewable:>15,.2f} MWh")
    print(f"  기준발전량:                 {result['base_generation']:>15,.2f} MWh")
    print(f"  의무공급비율:               {result['rps_ratio']:>15.1%}")
    print(f"{'='*60}")
    print(f"  의무공급량:                 {result['obligation_mwh']:>15,.2f} MWh")
    print(f"  의무공급량 (REC):           {result['obligation_rec']:>15,.2f} REC")
    print(f"{'='*60}\n")


if __name__ == '__main__':
    main()
