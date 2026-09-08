#!/usr/bin/env python3
"""Exact arithmetic checks for the three-bidder size-law result (standard library only)."""

from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work/reproduction/checks'
OUT.mkdir(parents=True, exist_ok=True)


def fee(t, v, theta=1):
    return t*t*(t-v)/(1-theta*t*t)


def gross(d, x):
    return 1+d*x-d*d


def main():
    checks = []

    def check(name, left, relation, right):
        valid = {"<": left < right, ">": left > right, "=": left == right,
                 "<=": left <= right, ">=": left >= right}[relation]
        assert valid, (name, left, relation, right)
        checks.append({"name": name, "left": str(left), "relation": relation,
                       "right": str(right), "difference": str(left-right),
                       "difference_display": float(left-right)})

    a, b = Q(9, 10), Q(11, 10)
    low, high = Q(14, 5), Q(10)
    critical, singleton, exclude_low, exhibit, exclude_high = (
        Q(21, 110), Q(2, 3), Q(7, 10), Q(4, 5), Q(83, 100))
    variance_max, variance_uniform = Q(1, 100), Q(1, 300)
    gross_max, normalized_max = Q(109, 100), Q(109, 90)
    check("max_variance_from_support_and_mean", (1-a)*(b-1), "=", variance_max)
    check("support_lower_endpoint_gross_max", gross(a, Q(1)), "=", gross_max)
    check("normalized_gross_max", gross(a, Q(1))/a, "=", normalized_max)
    check("positive_option_threshold", gross(b, critical), "=", Q(0))
    check("singleton_attainment", gross(b, singleton), "=", Q(157, 300))
    check("singleton_strict_positive", gross(b, singleton), ">", Q(0))
    check("no_funding_pairs_fail_low", normalized_max, "<", low)
    check("no_funding_pairs_fail_high", normalized_max, "<", high)

    check("low_pairs_excluded_t_le_0.7", gross_max+2*fee(exclude_low, Q(0)), "<", low*a)
    check("low_triples_excluded_t_le_0.7", gross_max+3*fee(exclude_low, Q(0)), "<", 4*low*a)
    check("low_exhibit_minimum_fee", fee(exhibit, variance_max), "=", Q(316, 225))
    check("low_exhibit_singleton_gross", gross(b, exhibit), "=", Q(67, 100))
    check("low_exhibit_singleton_succeeds", gross(b, exhibit), ">", Q(0))
    check("low_exhibit_pairs_succeed", gross(b, exhibit)+2*fee(exhibit, variance_max), ">", low*b)
    check("low_exhibit_triples_fail", gross_max+3*fee(exhibit, Q(0)), "<", 4*low*a)
    check("low_exhibit_success", 3*exhibit*(1-exhibit), "=", Q(12, 25))
    check("low_exhibit_beats_singleton", Q(12, 25), ">", Q(4, 9))

    check("high_pairs_excluded_t_le_0.83", gross_max+2*fee(exclude_high, Q(0)), "<", high*a)
    check("high_triples_excluded_t_le_0.83", gross_max+3*fee(exclude_high, Q(0)), "<", 4*high*a)
    check("high_anyentry_below_optimum", 1-exclude_high**3, "<", Q(4, 9))
    check("high_anyentry_below_regret_bound", 1-exclude_high**3, "<", Q(441, 1000))
    check("singleton_success_maximum", 3*singleton**2*(1-singleton), "=", Q(4, 9))

    for label, v in (("degenerate", Q(0)), ("uniform", variance_uniform), ("max_variance", variance_max)):
        check(label+"_no_funding_fee", fee(singleton, v, 0), "=", Q(8, 27)-Q(4, 9)*v)
        check(label+"_high_funded_fee", fee(singleton, v), "=", Q(8, 15)-Q(4, 5)*v)
        check(label+"_low_funded_fee_bound", fee(exclude_low, v), "=", Q(343, 510)-Q(49, 51)*v)
        check(label+"_fee_drop_identity", fee(exclude_low, v)-fee(singleton, v), "=", Q(71, 510)-Q(41, 255)*v)
    check("uniform_no_funding_recovery", fee(singleton, variance_uniform, 0), "=", Q(199, 675))
    check("uniform_high_funding_recovery", fee(singleton, variance_uniform), "=", Q(199, 375))
    check("uniform_low_fee_bound_recovery", fee(exclude_low, variance_uniform), "=", Q(10241, 15300))
    check("uniform_exhibit_recovery", fee(exhibit, variance_uniform), "=", Q(956, 675))
    check("uniform_drop_bound_recovery", Q(71, 510)-Q(41, 255)*variance_uniform, "=", Q(10609, 76500))
    check("uniform_class_fee_drop_bound", Q(71, 510)-Q(41, 255)*variance_max, "=", Q(3509, 25500))
    check("fee_drop_is_positive", Q(3509, 25500), ">", Q(0))
    check("low_leakage_regret", Q(12, 25)-Q(4, 9), "=", Q(8, 225))
    check("retained_low_threshold_singleton_bound", 3*exclude_low**2*(1-exclude_low), "=", Q(441, 1000))
    check("high_leakage_regret", Q(4, 9)-Q(441, 1000), "=", Q(31, 9000))

    receipt = {"status": "PASS", "arithmetic": "Exact Fraction arithmetic",
               "scope": "Arithmetic checks for the size-law comparison; the article supplies the proof.",
               "check_count": len(checks), "checks": checks,
               "sha256": {"code/checks/size_law_robustness.py": sha256(Path(__file__).read_bytes()).hexdigest()}}
    (OUT/"size_law_robustness.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(json.dumps({"status": "PASS", "exact_checks": len(checks)}, indent=2))


if __name__ == "__main__":
    main()
