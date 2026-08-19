#!/usr/bin/env python3
"""
전력거래 수익 계산기 (2026년 이중 정산 구조 반영)

SMP, REC, 예측 인센티브, 임밸런스 페널티를 포함한 종합 수익을 계산합니다.

정산 구조:
    1. SMP 정산금 (이중 정산):
       - Day-Ahead Market: Q_DA × SMP_DA
       - Real-Time Market: Q_Imbalance × SMP_RT

    2. REC 판매수익:
       - 현물시장: REC 수량 × 체결 단가
       - 장기계약: 발전량 × (계약단가 - SMP) + (발전량 × SMP)

    3. 예측 인센티브:
       - 발전량 × 인센티브 단가 (3~4원/kWh)
       - 조건: 예측 오차율 8% 이내

    4. 임밸런스 페널티:
       - |Q_Actual - Q_DA| × 페널티 계수
"""


def calculate_smp_settlement(
    q_da: float,
    smp_da: float,
    q_actual: float,
    smp_rt: float
) -> dict:
    """
    SMP 이중 정산 계산 (Two-Settlement System)

    Args:
        q_da: 하루전 시장 낙찰량 (MWh)
        smp_da: 하루전 시장 SMP (원/kWh)
        q_actual: 실제 발전량 (MWh)
        smp_rt: 실시간 시장 SMP (원/kWh)

    Returns:
        dict: {
            'da_revenue': 하루전 시장 정산금 (원),
            'imbalance_quantity': 임밸런스 수량 (MWh),
            'rt_revenue': 실시간 시장 정산금 (원),
            'total_smp_revenue': 총 SMP 정산금 (원)
        }
    """
    # 하루전 시장 정산금
    da_revenue = q_da * smp_da * 1000  # MWh → kWh 환산

    # 임밸런스 수량 = 실제 발전량 - 하루전 낙찰량
    imbalance_quantity = q_actual - q_da

    # 실시간 시장 정산금 (임밸런스에 대한 정산)
    rt_revenue = imbalance_quantity * smp_rt * 1000

    # 총 SMP 정산금
    total_smp_revenue = da_revenue + rt_revenue

    return {
        'da_revenue': da_revenue,
        'imbalance_quantity': imbalance_quantity,
        'rt_revenue': rt_revenue,
        'total_smp_revenue': total_smp_revenue,
    }


def calculate_rec_revenue(
    generation_mwh: float,
    weight: float = 1.0,
    market_type: str = 'spot',
    spot_price: float = None,
    contract_price: float = None,
    smp: float = None
) -> dict:
    """
    REC 판매수익 계산

    Args:
        generation_mwh: 발전량 (MWh)
        weight: REC 가중치 (기본 1.0)
        market_type: 'spot' (현물시장) 또는 'contract' (장기계약)
        spot_price: 현물시장 REC 단가 (원/REC)
        contract_price: 장기계약 단가 (원/kWh)
        smp: SMP 가격 (원/kWh, 장기계약 시 필요)

    Returns:
        dict: {
            'rec_quantity': REC 발급 수량,
            'rec_revenue': REC 판매수익 (원)
        }
    """
    # REC 수량 = 발전량(MWh) × 가중치 ÷ 1,000
    rec_quantity = generation_mwh * weight / 1000

    if market_type == 'spot':
        if spot_price is None:
            raise ValueError("현물시장 거래 시 spot_price가 필요합니다.")
        rec_revenue = rec_quantity * spot_price

    elif market_type == 'contract':
        if contract_price is None or smp is None:
            raise ValueError("장기계약 시 contract_price와 smp가 필요합니다.")
        # 장기계약: 발전량 × (계약단가 - SMP) + (발전량 × SMP)
        # = 발전량 × 계약단가 (고정 수익)
        rec_revenue = generation_mwh * contract_price * 1000

    else:
        raise ValueError(f"지원하지 않는 market_type: {market_type}")

    return {
        'rec_quantity': rec_quantity,
        'rec_revenue': rec_revenue,
    }


def calculate_forecast_incentive(
    generation_mwh: float,
    forecast_error_rate: float,
    incentive_rate: float = 3.5
) -> dict:
    """
    재생에너지 예측 인센티브 계산

    Args:
        generation_mwh: 발전량 (MWh)
        forecast_error_rate: 예측 오차율 (0.0 ~ 1.0)
        incentive_rate: 인센티브 단가 (원/kWh, 기본 3.5)

    Returns:
        dict: {
            'eligible': 인센티브 수령 가능 여부,
            'incentive': 인센티브 금액 (원)
        }
    """
    # 오차율 허용 범위: 8% 이내
    error_threshold = 0.08

    eligible = forecast_error_rate <= error_threshold

    if eligible:
        # 발전량 × 인센티브 단가
        incentive = generation_mwh * incentive_rate * 1000
    else:
        incentive = 0.0

    return {
        'eligible': eligible,
        'incentive': incentive,
    }


def calculate_imbalance_penalty(
    imbalance_quantity: float,
    penalty_coefficient: float = 1.5,
    smp_range: float = 10.0
) -> float:
    """
    임밸런스 페널티 계산

    Args:
        imbalance_quantity: 임밸런스 수량 (MWh)
        penalty_coefficient: 페널티 계수 (기본 1.5)
        smp_range: SMP 등락폭 (원/kWh, 기본 10.0)

    Returns:
        float: 페널티 금액 (원, 양수 = 차감)
    """
    # 페널티 = |임밸런스| × 페널티 계수 × SMP 등락폭
    penalty = abs(imbalance_quantity) * penalty_coefficient * smp_range * 1000

    return penalty


def calculate_total_revenue(
    q_da: float,
    smp_da: float,
    q_actual: float,
    smp_rt: float,
    rec_config: dict,
    forecast_error_rate: float = 0.0,
    incentive_rate: float = 3.5,
    penalty_coefficient: float = 1.5,
    smp_range: float = 10.0
) -> dict:
    """
    종합 수익 계산

    Args:
        q_da: 하루전 시장 낙찰량 (MWh)
        smp_da: 하루전 시장 SMP (원/kWh)
        q_actual: 실제 발전량 (MWh)
        smp_rt: 실시간 시장 SMP (원/kWh)
        rec_config: REC 설정 dict (예: {'market_type': 'spot', 'spot_price': 45000})
        forecast_error_rate: 예측 오차율 (0.0 ~ 1.0)
        incentive_rate: 예측 인센티브 단가 (원/kWh)
        penalty_coefficient: 임밸런스 페널티 계수
        smp_range: SMP 등락폭 (원/kWh)

    Returns:
        dict: 항목별 수익 및 총 수익
    """
    # 1. SMP 정산금
    smp_result = calculate_smp_settlement(q_da, smp_da, q_actual, smp_rt)

    # 2. REC 판매수익
    rec_result = calculate_rec_revenue(q_actual, **rec_config)

    # 3. 예측 인센티브
    forecast_result = calculate_forecast_incentive(
        q_actual, forecast_error_rate, incentive_rate
    )

    # 4. 임밸런스 페널티
    penalty = calculate_imbalance_penalty(
        smp_result['imbalance_quantity'],
        penalty_coefficient,
        smp_range
    )

    # 5. 총 수익
    total_revenue = (
        smp_result['total_smp_revenue']
        + rec_result['rec_revenue']
        + forecast_result['incentive']
        - penalty
    )

    return {
        'smp_settlement': smp_result,
        'rec_revenue': rec_result,
        'forecast_incentive': forecast_result,
        'imbalance_penalty': penalty,
        'total_revenue': total_revenue,
    }


def main():
    """CLI 실행 예제"""
    # 예제 데이터
    result = calculate_total_revenue(
        q_da=100.0,           # 하루전 낙찰량 100 MWh
        smp_da=120.0,         # 하루전 SMP 120원/kWh
        q_actual=105.0,       # 실제 발전량 105 MWh (5 MWh 초과)
        smp_rt=125.0,         # 실시간 SMP 125원/kWh
        rec_config={
            'market_type': 'spot',
            'spot_price': 45000,  # REC 현물 45,000원
            'weight': 1.0
        },
        forecast_error_rate=0.05,  # 오차율 5% (인센티브 대상)
        incentive_rate=3.5,
        penalty_coefficient=1.5,
        smp_range=10.0
    )

    print(f"\n{'='*60}")
    print(f"  전력거래 종합 수익 계산 결과")
    print(f"{'='*60}")
    print(f"\n[SMP 정산금]")
    print(f"  하루전 시장:          {result['smp_settlement']['da_revenue']:>15,.0f} 원")
    print(f"  실시간 시장:          {result['smp_settlement']['rt_revenue']:>15,.0f} 원")
    print(f"  임밸런스 수량:        {result['smp_settlement']['imbalance_quantity']:>15,.2f} MWh")
    print(f"  SMP 합계:             {result['smp_settlement']['total_smp_revenue']:>15,.0f} 원")

    print(f"\n[REC 판매수익]")
    print(f"  REC 수량:             {result['rec_revenue']['rec_quantity']:>15,.3f} REC")
    print(f"  REC 수익:             {result['rec_revenue']['rec_revenue']:>15,.0f} 원")

    print(f"\n[예측 인센티브]")
    print(f"  수령 가능:            {result['forecast_incentive']['eligible']}")
    print(f"  인센티브:             {result['forecast_incentive']['incentive']:>15,.0f} 원")

    print(f"\n[임밸런스 페널티]")
    print(f"  페널티:               {result['imbalance_penalty']:>15,.0f} 원")

    print(f"\n{'='*60}")
    print(f"  총 수익:              {result['total_revenue']:>15,.0f} 원")
    print(f"{'='*60}\n")


if __name__ == '__main__':
    main()
