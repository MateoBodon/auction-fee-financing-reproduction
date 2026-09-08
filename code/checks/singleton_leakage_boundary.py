#!/usr/bin/env python3
"""Exact checks for the common-singleton-leakage scope counterexample."""

from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work/reproduction/checks'
OUT.mkdir(parents=True, exist_ok=True)


def main():
    checks = []

    def equality(name, left, right):
        assert left == right, (name, left, right)
        checks.append({"name": name, "relation": "=", "left": str(left), "right": str(right)})

    def less(name, left, right):
        assert left < right, (name, left, right)
        checks.append({"name": name, "relation": "<", "left": str(left), "right": str(right)})

    # Three prespecified eta values check the displayed interval algebra,
    # including its lower boundary; they do not establish the universal proof.
    for eta in (Q(1, 4), Q(1, 2), Q(3, 4)):
        lower, upper = 1/(1+eta), 1/(2*eta)
        less(f"eta={eta}:nonempty_region", lower, upper)
        equality(f"eta={eta}:region_width", upper-lower,
                 (1-eta)/(2*eta*(1+eta)))
        equality(f"eta={eta}:pairs_fail_at_lower_boundary", (1+eta)*lower, Q(1))
        delta = eta*lower
        less(f"eta={eta}:positive_fee_at_lower_boundary", delta, Q(1, 2))
        equality(f"eta={eta}:optimal_fee", Q(1, 2)*(Q(1, 2)-delta), Q(1, 4)-delta/2)
        equality(f"eta={eta}:zero_fee_success_gap", Q(1, 2)-2*delta*(1-delta),
                 2*(Q(1, 2)-delta)**2)
        less(f"eta={eta}:zero_fee_bound_strict", 2*delta*(1-delta), Q(1, 2))

    # Exact coefficient identity for the global singleton optimum at selected
    # rational thresholds; the article proves the identity for all t.
    for t in (Q(0), Q(1, 4), Q(1, 2), Q(3, 4), Q(1)):
        equality(f"singleton_parabola_t={t}", 2*t*(1-t), Q(1, 2)-2*(t-Q(1, 2))**2)

    eta = Q(1, 2)
    gamma_a, gamma_b = Q(3, 4), Q(9, 10)
    delta_a, delta_b = eta*gamma_a, eta*gamma_b
    fee_a, fee_b = Q(1, 4)-delta_a/2, Q(1, 4)-delta_b/2
    equality("concrete_low_fee", fee_a, Q(1, 16))
    equality("concrete_high_fee", fee_b, Q(1, 40))
    equality("concrete_fee_decrease", fee_a-fee_b, Q(3, 80))
    less("concrete_fee_strict_decrease", fee_b, fee_a)
    less("concrete_high_fee_positive", Q(0), fee_b)
    less("concrete_pair_threshold_above_one_low", Q(1), delta_a+gamma_a)
    less("concrete_pair_threshold_above_one_high", Q(1), delta_b+gamma_b)
    less("concrete_singleton_loss_below_half", delta_b, Q(1, 2))

    receipt = {"status": "PASS", "arithmetic": "Exact Fraction arithmetic",
               "scope": "Arithmetic checks for the singleton-leakage example; the article supplies the proof.",
               "check_count": len(checks), "checks": checks,
               "example": {"eta": str(eta), "gamma_low": str(gamma_a), "gamma_high": str(gamma_b),
                           "optimal_cutoff_both": "1/2", "fee_low": str(fee_a), "fee_high": str(fee_b),
                           "success_both": "1/2"},
               "sha256": {"code/checks/singleton_leakage_boundary.py": sha256(Path(__file__).read_bytes()).hexdigest()}}
    (OUT/"singleton_leakage_boundary.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(json.dumps({"status": "PASS", "exact_checks": len(checks)}, indent=2))


if __name__ == "__main__":
    main()
