"""One-year structural model. Use a single monetary unit throughout."""
import math
from dataclasses import dataclass


class CalculationError(ValueError):
    pass


@dataclass(frozen=True)
class Result:
    other_liabilities: float
    threshold: float
    asset_value: float
    dtd: float
    equity_residual: float
    iterations: int


def normal_cdf(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def equity_value(asset, threshold, rate, sigma):
    """Merton equity value; rate and annual asset volatility are decimals."""
    d_plus = (math.log(asset / threshold) + rate + sigma * sigma / 2) / sigma
    return asset * normal_cdf(d_plus) - threshold * math.exp(-rate) * normal_cdf(d_plus - sigma)


def calculate(equity, current_liabilities, long_borrowings, total_liabilities,
              rate_percent, sigma, weight, *, max_iterations=200):
    values = (equity, current_liabilities, long_borrowings, total_liabilities,
              rate_percent, sigma, weight)
    if not all(math.isfinite(x) for x in values):
        raise CalculationError("Inputs must be finite numbers")
    if not 0 <= weight <= 1:
        raise CalculationError("Weight must be in [0, 1]")
    if equity <= 0 or sigma <= 0:
        raise CalculationError("Market capitalization and sigma must be positive")
    if min(current_liabilities, long_borrowings, total_liabilities) < 0:
        raise CalculationError("Liabilities cannot be negative")
    other = total_liabilities - current_liabilities - long_borrowings
    if other < 0:
        raise CalculationError("Total liabilities are less than CL + LTB")
    threshold = current_liabilities + 0.5 * long_borrowings + weight * other
    if not math.isfinite(threshold) or threshold <= 0:
        raise CalculationError("Default threshold must be finite and positive")
    rate = rate_percent / 100.0
    target = equity / threshold
    # Call bounds: C(V) <= V and C(V) >= V - L exp(-r).
    # Thus V/L is bracketed by E/L and E/L + exp(-r).
    try:
        lower, upper = target, target + math.exp(-rate)
    except OverflowError as exc:
        raise CalculationError("Rate exceeds numerical range") from exc
    if not (0 < lower < upper < math.inf):
        raise CalculationError("Invalid numerical bracket")
    tolerance = 1e-10 * target
    for iteration in range(1, max_iterations + 1):
        ratio = (lower + upper) / 2
        residual = equity_value(ratio, 1.0, rate, sigma) - target
        if abs(residual) <= tolerance and upper - lower <= 1e-11 * max(1.0, ratio):
            return Result(other, threshold, ratio * threshold,
                          math.log(ratio) / sigma, residual * threshold, iteration)
        if residual > 0:
            upper = ratio
        else:
            lower = ratio
    raise CalculationError("Asset-value solver did not converge")
