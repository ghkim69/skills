#!/usr/bin/env python3
"""
재생에너지 발전량 예측 오차율 계산기

예측값과 실측값을 비교하여 오차율을 계산하고, 인센티브/페널티 여부를 판정합니다.

오차율 계산식:
    오차율(%) = |실제값 - 예측값| / 설비용량 × 100

허용 기준 (2025/2026):
    - 허용 오차율: 8% 이내
    - 인센티브: 오차율 8% 이내 시 지급
    - 페널티: 오차율 초과 시 차감
"""

import math
from typing import List, Dict, Tuple


def calculate_error_rate(
    actual: float,
    forecast: float,
    capacity: float
) -> float:
    """
    예측 오차율 계산 (단일 시점)

    Args:
        actual: 실제 발전량 (kW 또는 MW)
        forecast: 예측 발전량 (kW 또는 MW)
        capacity: 설비 용량 (kW 또는 MW)

    Returns:
        float: 오차율 (0.0 ~ 1.0)

    Example:
        >>> error = calculate_error_rate(actual=800, forecast=750, capacity=1000)
        >>> print(f"오차율: {error:.1%}")
        오차율: 5.0%
    """
    if capacity <= 0:
        raise ValueError("설비 용량은 0보다 커야 합니다.")

    error_rate = abs(actual - forecast) / capacity

    return error_rate


def calculate_mae(
    actuals: List[float],
    forecasts: List[float]
) -> float:
    """
    MAE (Mean Absolute Error) 계산

    Args:
        actuals: 실제값 리스트
        forecasts: 예측값 리스트

    Returns:
        float: MAE 값
    """
    if len(actuals) != len(forecasts):
        raise ValueError("실제값과 예측값의 개수가 일치해야 합니다.")

    n = len(actuals)
    mae = sum(abs(a - f) for a, f in zip(actuals, forecasts)) / n

    return mae


def calculate_rmse(
    actuals: List[float],
    forecasts: List[float]
) -> float:
    """
    RMSE (Root Mean Squared Error) 계산

    Args:
        actuals: 실제값 리스트
        forecasts: 예측값 리스트

    Returns:
        float: RMSE 값
    """
    if len(actuals) != len(forecasts):
        raise ValueError("실제값과 예측값의 개수가 일치해야 합니다.")

    n = len(actuals)
    mse = sum((a - f) ** 2 for a, f in zip(actuals, forecasts)) / n
    rmse = math.sqrt(mse)

    return rmse


def calculate_mape(
    actuals: List[float],
    forecasts: List[float],
    epsilon: float = 1e-6
) -> float:
    """
    MAPE (Mean Absolute Percentage Error) 계산

    Args:
        actuals: 실제값 리스트
        forecasts: 예측값 리스트
        epsilon: 0으로 나누기 방지용 작은 값

    Returns:
        float: MAPE 값 (0.0 ~ 1.0)
    """
    if len(actuals) != len(forecasts):
        raise ValueError("실제값과 예측값의 개수가 일치해야 합니다.")

    n = len(actuals)
    mape = sum(
        abs((a - f) / (a + epsilon))
        for a, f in zip(actuals, forecasts)
    ) / n

    return mape


def evaluate_forecast_performance(
    actuals: List[float],
    forecasts: List[float],
    capacity: float,
    error_threshold: float = 0.08
) -> Dict:
    """
    예측 성능 종합 평가

    Args:
        actuals: 실제 발전량 리스트 (15분 단위)
        forecasts: 예측 발전량 리스트 (15분 단위)
        capacity: 설비 용량
        error_threshold: 허용 오차율 (기본 0.08 = 8%)

    Returns:
        dict: {
            'n_samples': 샘플 개수,
            'average_error_rate': 평균 오차율,
            'max_error_rate': 최대 오차율,
            'mae': MAE,
            'rmse': RMSE,
            'mape': MAPE,
            'eligible_for_incentive': 인센티브 수령 가능 여부,
            'success_rate': 허용 오차 이내 비율
        }
    """
    if len(actuals) != len(forecasts):
        raise ValueError("실제값과 예측값의 개수가 일치해야 합니다.")

    n_samples = len(actuals)

    # 시점별 오차율 계산
    error_rates = [
        calculate_error_rate(a, f, capacity)
        for a, f in zip(actuals, forecasts)
    ]

    # 통계 계산
    average_error_rate = sum(error_rates) / n_samples
    max_error_rate = max(error_rates)

    mae = calculate_mae(actuals, forecasts)
    rmse = calculate_rmse(actuals, forecasts)
    mape = calculate_mape(actuals, forecasts)

    # 허용 오차 이내 비율
    success_count = sum(1 for er in error_rates if er <= error_threshold)
    success_rate = success_count / n_samples

    # 인센티브 수령 가능 여부 (평균 오차율 기준)
    eligible = average_error_rate <= error_threshold

    return {
        'n_samples': n_samples,
        'average_error_rate': average_error_rate,
        'max_error_rate': max_error_rate,
        'mae': mae,
        'rmse': rmse,
        'mape': mape,
        'eligible_for_incentive': eligible,
        'success_rate': success_rate,
    }


def detect_forecast_bias(
    actuals: List[float],
    forecasts: List[float]
) -> Tuple[str, float]:
    """
    예측 편향 감지 (과대/과소 예측 패턴)

    Args:
        actuals: 실제값 리스트
        forecasts: 예측값 리스트

    Returns:
        tuple: (편향 방향, 평균 편향량)
            - 방향: 'over' (과대 예측), 'under' (과소 예측), 'neutral' (중립)
            - 평균 편향량: 음수면 과소, 양수면 과대
    """
    if len(actuals) != len(forecasts):
        raise ValueError("실제값과 예측값의 개수가 일치해야 합니다.")

    # 편향 = 예측값 - 실제값 (양수면 과대, 음수면 과소)
    biases = [f - a for a, f in zip(actuals, forecasts)]
    average_bias = sum(biases) / len(biases)

    # 편향 방향 판정 (±5% 이내는 중립)
    if average_bias > 5:
        direction = 'over'  # 과대 예측
    elif average_bias < -5:
        direction = 'under'  # 과소 예측
    else:
        direction = 'neutral'

    return direction, average_bias


def main():
    """CLI 실행 예제"""
    import argparse

    # 예제 데이터 (1일 = 96개 15분 단위)
    capacity = 1000  # 1 MW

    # 실제 발전량 (시뮬레이션)
    actuals = [
        0, 0, 0, 0, 0, 0,  # 00:00~01:30 (야간)
        50, 100, 200, 350, 500, 650,  # 01:45~04:30 (일출)
        750, 820, 870, 900, 920, 940,  # 04:45~06:00 (상승)
        950, 960, 970, 975, 980, 985,  # 06:15~07:30 (오전)
        990, 995, 998, 1000, 1000, 1000,  # 07:45~09:00 (정오 접근)
        1000, 1000, 998, 995, 990, 985,  # 09:15~10:30 (정오)
        980, 970, 960, 950, 930, 900,  # 10:45~12:00 (하강 시작)
        870, 830, 780, 720, 650, 580,  # 12:15~13:30
        500, 420, 340, 260, 180, 100,  # 13:45~15:00 (일몰)
        50, 20, 5, 0, 0, 0,  # 15:15~16:30
    ] + [0] * 32  # 16:45~23:45 (야간)

    # 예측 발전량 (±5~10% 오차)
    forecasts = [
        a * 1.05 if 10 <= i < 50 else a * 0.95
        for i, a in enumerate(actuals)
    ]

    # 평가
    result = evaluate_forecast_performance(
        actuals=actuals,
        forecasts=forecasts,
        capacity=capacity
    )

    # 편향 감지
    bias_direction, bias_value = detect_forecast_bias(actuals, forecasts)

    print(f"\n{'='*60}")
    print(f"  예측 성능 평가 결과")
    print(f"{'='*60}")
    print(f"  샘플 개수:            {result['n_samples']:>15,d} 개 (15분 단위)")
    print(f"  설비 용량:            {capacity:>15,.0f} kW")
    print(f"\n[오차율 분석]")
    print(f"  평균 오차율:          {result['average_error_rate']:>15.2%}")
    print(f"  최대 오차율:          {result['max_error_rate']:>15.2%}")
    print(f"  성공률 (8% 이내):     {result['success_rate']:>15.2%}")
    print(f"\n[정확도 지표]")
    print(f"  MAE:                  {result['mae']:>15,.2f} kW")
    print(f"  RMSE:                 {result['rmse']:>15,.2f} kW")
    print(f"  MAPE:                 {result['mape']:>15.2%}")
    print(f"\n[편향 분석]")
    print(f"  예측 편향:            {bias_direction}")
    print(f"  평균 편향량:          {bias_value:>15,.2f} kW")
    print(f"\n{'='*60}")
    print(f"  인센티브 수령 가능:   {'예' if result['eligible_for_incentive'] else '아니오'}")
    print(f"{'='*60}\n")


if __name__ == '__main__':
    main()
