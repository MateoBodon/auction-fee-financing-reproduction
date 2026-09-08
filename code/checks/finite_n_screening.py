#!/usr/bin/env python3
"""Reproduce checks for the finite-N screening-only theorem.

Python standard library only. The article's "What screening alone can do" section and
its corresponding appendix contain the analytical proofs. These finite implementation checks support
the proofs and do not replace them.
"""

from fractions import Fraction as Q
from hashlib import sha256
from math import comb, isfinite, log
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from screening import solve_screening, log_normalized_derivative, exponential_policy


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work/reproduction/checks'
OUT.mkdir(parents=True, exist_ok=True)


def positive(x):
    return max(x, 0)


def objective(q, z):
    n_bidders = len(z) - 1
    return 1 - q**n_bidders - sum(
        comb(n_bidders, k) * q**(n_bidders-k) * positive(z[k]-q)**k
        for k in range(2, n_bidders+1)
    )


def derivative_direct(q, z):
    """Differentiate the failure-event polynomial before reindexing."""
    n_bidders = len(z) - 1
    value = -n_bidders * q**(n_bidders-1)
    for k in range(2, n_bidders+1):
        v = positive(z[k]-q)
        if k < n_bidders:
            value -= comb(n_bidders, k)*(n_bidders-k)*q**(n_bidders-k-1)*v**k
        value += comb(n_bidders, k)*k*q**(n_bidders-k)*v**(k-1)
    return value


def normalized(q, z):
    """F from the telescoping normalized derivative, equation (3)."""
    n = len(z) - 2
    return sum(
        comb(n, j) * (
            positive(z[j+1]/q-1)**j - positive(z[j]/q-1)**j
        )
        for j in range(1, n+1)
    )


def optimizer_bound(z):
    n_bidders = len(z) - 1
    return max(
        [Q(n_bidders-k, n_bidders-1)*z[k] for k in range(2, n_bidders)]
        or [Q(0)]
    )


def optimizer_interval(z, iterations=90):
    """Exact rational bisection, returning a globally certified root bracket.

    Its global interpretation depends on the analytic strict-decrease proof.
    Every bisection sign is checked in exact Fraction arithmetic.
    """
    if z[-1] == 0:
        return Q(0), Q(0)
    lo, hi = Q(0), z[-1]
    for _ in range(iterations):
        mid = (lo+hi)/2
        if normalized(mid, z) >= 1:
            lo = mid
        else:
            hi = mid
    assert normalized(lo, z) >= 1
    assert normalized(hi, z) < 1
    return lo, hi


def n3_solution(a, b):
    return max(b/2, (a+b)/3)


def run():
    counts = {
        "exact_derivative_identities": 0,
        "exact_n3_closed_forms": 0,
        "exact_combinatorial_strict_bounds": 0,
        "certified_optimum_bounds": 0,
        "certified_monotone_comparisons": 0,
        "direct_objective_comparisons": 0,
        "uniform_n3_recoveries": 0,
        "stable_solver_crosschecks": 0,
        "near_zero_overflow_guards": 0,
    }
    examples = []

    # A finite, prespecified structural family spanning bidder counts, levels,
    # and convexity of the ordered loss quantiles. No empirical parameter fitting.
    for n_bidders in range(2, 13):
        for exponent in (1, 2, 3):
            for level in (Q(1, 3), Q(1)):
                z = [Q(0)] + [level*Q(k-1, n_bidders-1)**exponent
                              for k in range(1, n_bidders+1)]
                w = [Q(0), Q(0)] + [v+Q(1, 4)*(1-v) for v in z[2:]]
                for q in (Q(1, 10), Q(1, 3), Q(3, 5), Q(9, 10)):
                    expected = n_bidders*q**(n_bidders-1)*(normalized(q, z)-1)
                    assert derivative_direct(q, z) == expected
                    counts["exact_derivative_identities"] += 1

                lo, hi = optimizer_interval(z)
                numerical = solve_screening(z[1:])
                assert abs(numerical.q-float((lo+hi)/2)) < 2e-12
                counts["stable_solver_crosschecks"] += 1
                wlo, whi = optimizer_interval(w)
                bound = optimizer_bound(z)
                assert lo > bound
                assert hi < z[-1]
                counts["certified_optimum_bounds"] += 1
                # Monotonicity can be weak: increases in inactive loss
                # thresholds can leave the exact root unchanged.
                if w == z:
                    assert (wlo, whi) == (lo, hi)
                elif wlo == lo and normalized(lo, z) == normalized(lo, w) == 1:
                    pass
                else:
                    assert wlo > hi
                counts["certified_monotone_comparisons"] += 1

                # Direct objective evaluations bracket the maximum from both
                # sides, independent of the reindexed derivative implementation.
                mid = (lo+hi)/2
                value = objective(mid, z)
                for shift in (Q(1, 100), Q(1, 10), Q(1, 3)):
                    for other in (max(Q(0), mid-shift), min(Q(1), mid+shift)):
                        assert value > objective(other, z)
                        counts["direct_objective_comparisons"] += 1
                if exponent == 2 and level == 1 and n_bidders in (2, 3, 5, 10):
                    examples.append({
                        "N": n_bidders,
                        "loss_quantiles": [str(v) for v in z[1:]],
                        "q_lower_exact": str(lo),
                        "q_upper_exact": str(hi),
                        "q_display": float(mid),
                        "B_exact": str(bound),
                        "success_display": float(value),
                    })

    for b_numerator in range(13):
        for a_numerator in range(b_numerator+1):
            a, b = Q(a_numerator, 12), Q(b_numerator, 12)
            z = [Q(0), Q(0), a, b]
            q = n3_solution(a, b)
            if q == 0:
                assert a == b == 0 and objective(q, z) == 1
            else:
                assert derivative_direct(q, z) == 0
                assert normalized(q, z) == 1
                assert q > optimizer_bound(z)
            counts["exact_n3_closed_forms"] += 1

    # The lower bound establishing q*>B has a short universal proof; exact
    # arithmetic here catches coefficient/indexing errors in its transcription.
    for n in range(2, 64):
        for r in range(1, n):
            lhs = comb(n, r)*Q(r, n-r)**r
            assert lhs >= Q(n, n-r)**r > 1
            counts["exact_combinatorial_strict_bounds"] += 1

    for leakage in (Q(0), Q(1, 10), Q(1, 4), Q(1, 3), Q(1, 2), Q(3, 4), Q(1), Q(2)):
        result = n3_solution(min(leakage, Q(1)), min(4*leakage, Q(1)))
        if leakage <= Q(1, 4):
            accepted = 2*leakage
        elif leakage <= Q(1, 2):
            accepted = Q(1, 2)
        elif leakage <= 1:
            accepted = (leakage+1)/3
        else:
            accepted = Q(2, 3)
        assert result == accepted
        counts["uniform_n3_recoveries"] += 1

    # These cases make raw powers of z/q overflow; the log-domain evaluator
    # must stay finite. Very small leakage must also retain a positive root.
    for n_bidders in (2, 3, 10, 100):
        z = [Q(k-1, n_bidders-1) for k in range(1, n_bidders+1)]
        assert isfinite(log_normalized_derivative(1e-300, z))
        assert log_normalized_derivative(1e-300, z) > 0
        counts["near_zero_overflow_guards"] += 1
        tiny = exponential_policy(n_bidders, 1e-300)
        assert 0 < tiny["q"] < 1e-300*(n_bidders-1)**2
        counts["near_zero_overflow_guards"] += 1
    for q in (Q(1, 10), Q(1, 4), Q(2, 5)):
        z = [Q(0), Q(0), Q(1, 3), Q(4, 5), Q(1)]
        exact = normalized(q, z)
        assert abs(log_normalized_derivative(float(q), z[1:])-log(float(exact))) < 2e-12
        counts["stable_solver_crosschecks"] += 1

    receipt = {
        "status": "PASS",
        "scope": "Finite implementation checks supporting the analytical screening proof.",
        "arithmetic": "Python standard-library Fraction for 2844 structural checks and exact root brackets; 77 additional floating-point solver/overflow crosschecks. Exact brackets use 90 rational bisections.",
        "counts": counts,
        "total_checks": sum(counts.values()),
        "examples": examples,
        "source_sha256": {
            str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest()
            for path in (Path(__file__).resolve(), ROOT/"code/screening.py")
        },
    }
    (OUT/"finite_n_screening.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(json.dumps({"status": receipt["status"], "counts": counts,
                      "total_checks": receipt["total_checks"]}, indent=2))


if __name__ == "__main__":
    run()
