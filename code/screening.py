"""Global screening-only policy from the monotone scalar equation.

The standard-library solver implements the article's "Global screening monotonicity" theorem. Inputs are
loss quantiles (z_1,...,z_N), with z_1=0 and 0<=z_1<=...<=z_N<=1. The normalized
derivative is evaluated in logarithms: no power of z/q is formed near q=0.
"""

from dataclasses import dataclass
from math import exp, expm1, fsum, isfinite, lgamma, log, log1p
from typing import Sequence


@dataclass(frozen=True)
class ScreeningSolution:
    q: float
    lower: float
    upper: float
    iterations: int
    optimizer_lower_bound: float


def _validate(loss_quantiles: Sequence[float]) -> tuple[float, ...]:
    z = tuple(float(value) for value in loss_quantiles)
    if len(z) < 2 or z[0] != 0.0:
        raise ValueError("Supply N>=2 loss quantiles, starting with z_1=0.")
    if any(not isfinite(value) or value < 0.0 or value > 1.0 for value in z):
        raise ValueError("Loss quantiles must be finite and in [0,1].")
    if any(a > b for a, b in zip(z, z[1:])):
        raise ValueError("Loss quantiles must be weakly increasing.")
    return z


def _log_normalized(q: float, z: tuple[float, ...]) -> float:
    """log F(q;z), evaluated without overflow or subtracting large powers."""
    if q <= 0:
        return float("inf") if z[-1] > 0 else float("-inf")
    if q >= z[-1]:
        return float("-inf")
    n = len(z)-1
    log_q = log(q)
    terms = []
    for j in range(1, n+1):
        a, b = z[j], z[j-1]
        if a <= q or a == b:
            continue
        width = a-q
        # [(a-q)^j-(b-q)_+^j]/q^j.  The positive difference is
        # factored before taking logs; expm1 protects close a and b.
        correction = 0.0
        if b > q:
            relative_gap = min(1.0, (a-b)/width)
            if relative_gap < 1.0:
                correction = log(-expm1(j*log1p(-relative_gap)))
        log_binomial = lgamma(n+1)-lgamma(j+1)-lgamma(n-j+1)
        terms.append(log_binomial+j*(log(width)-log_q)+correction)
    if not terms:
        return float("-inf")
    largest = max(terms)
    return largest+log(fsum(exp(term-largest) for term in terms))


def log_normalized_derivative(q: float, loss_quantiles: Sequence[float]) -> float:
    """Public log-F evaluator; log F=0 characterizes the optimum."""
    z = _validate(loss_quantiles)
    if not isfinite(q) or q < 0 or q > 1:
        raise ValueError("q must be finite and in [0,1].")
    return _log_normalized(q, z)


def solve_screening(loss_quantiles: Sequence[float], *,
                    relative_tolerance: float = 2e-13,
                    max_iterations: int = 200) -> ScreeningSolution:
    """Bisect the unique global optimum with relative bracket tolerance.

    The bracket is a floating-point numerical enclosure, not an interval-
    arithmetic proof. The independent verification script uses exact rational
    brackets. Global optimality follows from the article's analytic theorem.
    """
    z = _validate(loss_quantiles)
    if not 0 < relative_tolerance < 1 or max_iterations < 1:
        raise ValueError("Use 0<tolerance<1 and a positive iteration limit.")
    n_bidders = len(z)
    bound = max([(n_bidders-k)*z[k-1]/(n_bidders-1)
                 for k in range(2, n_bidders)] or [0.0])
    if z[-1] == 0:
        return ScreeningSolution(0.0, 0.0, 0.0, 0, 0.0)
    lower, upper = 0.0, z[-1]
    iterations = 0
    for iterations in range(1, max_iterations+1):
        mid = lower+(upper-lower)/2
        if mid == lower or mid == upper:  # Floating-point resolution reached.
            break
        if _log_normalized(mid, z) >= 0:
            lower = mid
        else:
            upper = mid
        if upper-lower <= relative_tolerance*upper:
            break
    else:
        raise ArithmeticError("Root bracket did not attain requested tolerance.")
    q = lower+(upper-lower)/2
    return ScreeningSolution(q, lower, upper, iterations, bound)


def success_probability(q: float, loss_quantiles: Sequence[float]) -> float:
    """Evaluate the original failure-event objective, independently of F."""
    from math import comb
    z = _validate(loss_quantiles)
    if not isfinite(q) or q < 0 or q > 1:
        raise ValueError("q must be finite and in [0,1].")
    n_bidders = len(z)
    failure = fsum(comb(n_bidders, k)*q**(n_bidders-k)*max(z[k-1]-q, 0)**k
                   for k in range(2, n_bidders+1))
    return 1-q**n_bidders-failure


def exponential_policy(n_bidders: int, gamma: float) -> dict[str, float | int]:
    """Illustration only: X~Exponential(1), lambda_k=gamma(k-1)^2."""
    if not isinstance(n_bidders, int) or n_bidders < 2:
        raise ValueError("Use an integer N>=2.")
    if not isfinite(gamma) or gamma < 0:
        raise ValueError("gamma must be finite and nonnegative.")
    z = tuple(-expm1(-gamma*(k-1)**2) for k in range(1, n_bidders+1))
    solution = solve_screening(z)
    q = solution.q
    cutoff = -log1p(-q)
    fee = q**(n_bidders-1)*cutoff
    return {"N": n_bidders, "gamma": gamma, "q": q, "cutoff": cutoff,
            "fee": fee, "success": success_probability(q, z),
            "q_lower": solution.lower, "q_upper": solution.upper,
            "iterations": solution.iterations}
