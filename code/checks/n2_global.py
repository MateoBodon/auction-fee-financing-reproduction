"""Exact global certificates for Figure 2, contributed by OpenAI Codex.

Inputs are the decimal strings in the public tables. See N2_CERTIFICATE.md.
No import of the policy solver, plotting code or reference payloads.
"""
import csv
from fractions import Fraction as F
from pathlib import Path

FIGURES = Path(__file__).resolve().parents[2] / "figures"
HALF = F(1, 2)
REGRET = F("1e-24")
DISPLAY = F("1e-15")
LEAKAGE_RADIUS = F("1e-15")
CUTOFF_RADIUS = F("5e-15")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fee(q, t):
    require(0 <= q <= 1 and 0 <= t < 1, "outside finite-fee domain")
    return t**2 / (1 - q*t)


def pair(q, L, t):
    """Pair-preserving expression before imposing the singleton floor."""
    if q == t == 1:
        return F(0)  # continuous limit of the pair expression at full financing
    gap = max(0, L - t*(1 + q*t)/(1 - q*t))
    return 1 - t**2 - gap**2


def success(q, L, t):
    return max(2*t*(1-t), pair(q, L, t))


def quartic(q, L, v, t):
    """Cleared level polynomial P and its derivative in the cutoff."""
    a = L**2 + v - 1
    p = a*(1-q*t)**2 - 2*L*t + 2*t**2 + 2*q**2*t**3*(L+t)
    dp = -2*q*a*(1-q*t) - 2*L + 4*t + 2*q**2*t**2*(3*L+4*t)
    return p, dp


def certify_pair_cap(q, L, v, x):
    """Prove the pair expression is strictly below v for ALL cutoffs."""
    require(0 <= q <= 1 and L >= 0 and 0 <= x < 1 and v > 0, "invalid cap inputs")
    require(L**2 + v >= 1, "level below the zero-cutoff value")
    p, dp = quartic(q, L, v, x)
    # P'' >= 4. The minimum of its quadratic lower bound is p - dp**2/8.
    require(8*p > dp**2, f"uncertified upper bound at share {q}, leakage {L}")


def check_switch(q, x, L, high, low, loss):
    """Enclose the true switch using two rational leakage witnesses."""
    require(0 < q <= 1 and HALF < x < 1 and L > 1, "invalid switch inputs")
    lo, hi = L - LEAKAGE_RADIUS, L + LEAKAGE_RADIUS
    require(success(q, lo, x) > HALF, f"no lower witness at share {q}")
    certify_pair_cap(q, hi, HALF, x)

    # Bound |P'(x)| at the unknown true leakage by expanding around L.
    _, dp = quartic(q, L, HALF, x)
    b = 2*q*(1-q*x)
    slope = -2*b*L - 2 + 6*q**2*x**2
    error = abs(slope)*LEAKAGE_RADIUS + b*LEAKAGE_RADIUS**2
    require(abs(dp) + error < 4*CUTOFF_RADIUS, f"cutoff outside tolerance at share {q}")
    require(abs(fee(q, x) - high) < DISPLAY and abs(fee(q, HALF) - low) < DISPLAY,
            f"switch fees at share {q}")
    # At leakage six the stored cutoff yields only singleton successes.
    require(success(q, 6, x) == 2*x*(1-x) and hi <= 6, "retention horizon too short")
    require(abs(HALF - success(q, 6, x) - loss) < DISPLAY, f"retention loss at share {q}")
    return hi


def check_policy(q, L, t, f, s, upper_switch):
    require(L >= 0 and abs(fee(q, t) - f) < DISPLAY, f"fee at {q}, {L}")
    value = success(q, L, t)
    require(abs(value - s) < DISPLAY, f"success at {q}, {L}")
    # The exact switch proof covers the entire singleton plateau.
    if q in upper_switch and L >= upper_switch[q]:
        require(t == HALF and value == HALF, f"singleton plateau at {q}, {L}")
    else:
        require(value >= HALF, f"dominated by singleton floor at {q}, {L}")
        certify_pair_cap(q, L, value + REGRET, t)


def check_comparison(L, t, s, fixed):
    require(L >= 0 and 0 <= t < 1, "invalid comparison inputs")
    value = pair(F(1), L, t)
    require(value == success(F(1), L, t) and abs(value - s) < DISPLAY,
            f"pair value at {L}")
    require(abs(success(F(1), L, HALF) - fixed) < DISPLAY, f"fixed cutoff at {L}")
    certify_pair_cap(F(1), L, value + REGRET, t)


def read_rows(name, fields):
    with (FIGURES / name).open(newline="", encoding="utf-8") as stream:
        table = csv.reader(stream)
        require(next(table) == fields.split(), f"unexpected columns in {name}")
        return [tuple(map(F, row)) for row in table]


def main():
    switches = read_rows("crossover_values.csv",
                         "theta cutoff leakage high_fee singleton_fee maximal_retention_regret")
    require([row[0] for row in switches] == list(map(F, (".01", ".05", ".1", ".25", ".5", "1"))),
            "unexpected switch shares")
    upper = {row[0]: check_switch(*row) for row in switches}
    print(f"PASS {len(upper)} global switches, leakage within 1e-15 and cutoff within 5e-15")

    policies = read_rows("financing_policies.csv", "theta leakage cutoff fee success")
    expected = [(q, F(i, 40)) for q in (0, F(1, 4), HALF, 1) for i in range(241)]
    require([row[:2] for row in policies] == expected, "unexpected policy grid")
    for row in policies:
        check_policy(*row, upper)
    print(f"PASS {len(policies)} global policy bounds, success regret below 1e-24")

    values = read_rows("financing_policy_values.csv",
                       "leakage interior_cutoff interior_success fixed_cutoff_success")
    require([row[0] for row in values] == [F(i, 50) for i in range(301)],
            "unexpected comparison grid")
    for row in values:
        check_comparison(*row)
    print(f"PASS {len(values)} pair bounds and fixed-cutoff comparisons")


if __name__ == "__main__":
    main()
