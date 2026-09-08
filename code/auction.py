"""Analytic policies used in the manuscript figures.

No parameter estimation or numerical global fee search occurs here. The
two-bidder solver uses the proved monotone equations and compares their
globally exhaustive branches. See the article section "Two bidders: the global financing comparison" and its proofs.
"""
from dataclasses import dataclass
from math import isfinite, sqrt


def bisect_increasing(function, low, high, target=0.0):
    """Solve a continuous increasing equation within a supplied bracket."""
    if function(low) > target or function(high) < target:
        raise ValueError("The target must be bracketed in increasing order.")
    for _ in range(90):
        middle = low + (high-low)/2
        if middle == low or middle == high:
            break
        if function(middle) < target:
            low = middle
        else:
            high = middle
    return low + (high-low)/2


def fee2(t, theta):
    if not (0 <= theta <= 1 and 0 <= t <= 1):
        raise ValueError("Use a cutoff and financing share in [0,1].")
    return t*t/(1-theta*t) if theta*t < 1 else float("inf")


def h2(t, theta):
    return t + 2*theta*fee2(t, theta)


def hprime2(t, theta):
    return 2/(1-theta*t)**2 - 1


def j2(t, theta):
    return h2(t, theta) + t/hprime2(t, theta)


def peak_value2(t, theta):
    return 1-t*t-(t/hprime2(t, theta))**2


def success2(t, leakage, theta):
    if not isfinite(leakage) or leakage < 0:
        raise ValueError("Leakage must be finite and nonnegative.")
    if t == 1:
        return 0.0
    excluded_interval = min(max(leakage-h2(t, theta), 0), 1-t)
    return 1-t*t-excluded_interval**2


@dataclass(frozen=True)
class Crossover:
    theta: float
    cutoff: float
    leakage: float
    high_fee: float
    singleton_fee: float
    maximal_retention_regret: float


def crossover2(theta):
    if not 0 < theta <= 1:
        raise ValueError("A downward crossing exists only for 0<theta<=1.")
    b = 1/(1-theta+sqrt((1-theta)**2+theta**2))
    tc = bisect_increasing(lambda t: -peak_value2(t, theta), .5,
                           min(b, 1/sqrt(2)), -.5)
    return Crossover(theta, tc, j2(tc, theta), fee2(tc, theta),
                     fee2(.5, theta), 2*(tc-.5)**2)


def policy2(leakage, theta):
    """Return the optimal cutoff, choosing the lower cutoff at an exact tie."""
    if not 0 <= theta <= 1 or not isfinite(leakage) or leakage < 0:
        raise ValueError("Use theta in [0,1] and finite nonnegative leakage.")
    if theta == 0:
        return min(leakage/2, .5)
    crossing = crossover2(theta)
    if leakage >= crossing.leakage:
        return .5
    return bisect_increasing(lambda t: j2(t, theta), 0, crossing.cutoff,
                             leakage)


def fee3(t, theta, variance=1/300):
    """Mean-one size law on [.9,1.1]; valid only where option is nonnegative."""
    if not (21/110 <= t < 1 and 0 <= theta <= 1 and 0 <= variance <= .01):
        raise ValueError("The simplified moment formula is outside its domain.")
    return t*t*(t-variance)/(1-theta*t*t)


def singleton_certificate(n_bidders, theta, a=.9, g_upper=1.09):
    """Primitive sufficient threshold, not an exact phase transition."""
    if not isinstance(n_bidders, int) or n_bidders < 2 or not 0 <= theta <= 1:
        raise ValueError("Use N>=2 and theta in [0,1].")
    if a <= 0 or g_upper <= 0:
        raise ValueError("The support lower bound and surplus bound are positive.")
    ts = (n_bidders-1)/n_bidders
    bs = ts**(n_bidders-1)
    rc = (1-bs)**(1/n_bidders)
    funded = theta*rc**(n_bidders-1)
    return (g_upper/a)*(1+funded)/(1-funded)
