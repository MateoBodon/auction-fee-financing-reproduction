"""Exact rational checks of one fixed analytic witness; no optimization/sweep."""
from fractions import Fraction as F
import json

eps = F(1, 100_000_000)
v = F(1, 30_000)
def fee(t):
    return t * (t-v)/(1-t)

dlo, dhi = F(99,100), F(101,100)
lo, hi = F(12,5), F(5)
sup_value = 1-dlo*dlo+dlo
singleton_margin = 1-dhi*dhi+F(1,10)*dhi
low_pair_fail_gap = lo*dlo-sup_value-2*fee(F(11,20))
high_pair_fail_gap = hi*dlo-sup_value-2*fee(F(18,25))
low_all_success_margin = 1-dhi*dhi+F(31,50)*dhi+2*fee(F(31,50))-lo*dhi
entry_error_exact = 20*eps/(F(1,10)-eps)
entry_error = 201*eps
objective_error = 1000*eps
coupling_bound = 3*eps + 4*entry_error/dlo
upper_expectation = 1+F(9,10)+fee(F(9,10))
upper_tail_entry = 1-(F(9,10)*(1-eps))**2
lower_tail_pair_fail_gap = lo*dlo-sup_value-2*(fee(F(1,10))+entry_error)

# Stronger consequence of the same objective bound: every high-leakage optimum
# is inside (.496,.504), since its singleton success loss there exceeds 2*error.
high_cutoff_radius = F(1,250)
outside_radius_gap = 2*high_cutoff_radius**2-2*objective_error
low_fee_lower = fee(F(11,20))-entry_error
high_fee_upper = fee(F(63,125))+entry_error
fee_separation = low_fee_lower-high_fee_upper

assert singleton_margin > 0
assert low_pair_fail_gap > 0 and high_pair_fail_gap > 0
assert low_all_success_margin > F(205,1000)
assert fee(F(31,50)) == F(576569,570000)
assert fee(F(11,20)) == F(181489,270000)
assert fee(F(1,2)) == F(14999,30000)
assert upper_expectation < 10
assert entry_error_exact < entry_error
assert coupling_bound < objective_error
assert upper_tail_entry < F(191,1000)
assert lower_tail_pair_fail_gap > 0
assert outside_radius_gap > 0
assert fee_separation > F(16,100)
assert 1-F(31,50)**2-objective_error > F(1,2)+objective_error
assert F(1,2)-objective_error > F(495,1000)+objective_error

items = {
    'singleton_margin': singleton_margin,
    'low_pair_fail_gap': low_pair_fail_gap,
    'high_pair_fail_gap': high_pair_fail_gap,
    'low_all_success_margin': low_all_success_margin,
    'entry_error_exact': entry_error_exact,
    'entry_error_used': entry_error,
    'coupling_bound': coupling_bound,
    'objective_error_used': objective_error,
    'upper_expectation': upper_expectation,
    'upper_tail_entry': upper_tail_entry,
    'lower_tail_pair_fail_gap': lower_tail_pair_fail_gap,
    'high_cutoff_radius': high_cutoff_radius,
    'outside_radius_gap': outside_radius_gap,
    'low_fee_strict_lower': low_fee_lower,
    'high_fee_strict_upper': high_fee_upper,
    'all_optimizer_fee_gap_strict_lower': fee_separation,
}
print(json.dumps({k: {'exact': str(x), 'decimal': float(x)} for k,x in items.items()}, indent=2))
