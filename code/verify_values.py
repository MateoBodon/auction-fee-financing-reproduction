"""Cross-check integrated values against retained exact and high-precision evidence."""
from pathlib import Path
from fractions import Fraction as F
import json
import math

from auction import crossover2, fee2, fee3, success2, singleton_certificate
from screening import solve_screening

ROOT = Path(__file__).resolve().parents[1]
reference = json.loads((ROOT/"data/reference/n2_scalar.json").read_text())
cross = crossover2(1)
for actual, key in [(cross.cutoff,"crossover_threshold"),(cross.leakage,"crossover_leakage"),
                    (cross.high_fee,"fee_before_drop")]:
    assert abs(actual-float(reference[key])) < 3e-14, key
assert abs(success2(.5,cross.leakage,1)-.5)<1e-14
assert abs(success2(cross.cutoff,cross.leakage,1)-.5)<1e-14
assert abs(fee3(2/3,0)-float(F(199,675)))<1e-14
assert abs(fee3(2/3,1)-float(F(199,375)))<1e-14
assert abs(fee3(.8,1)-float(F(956,675)))<1e-14
assert abs(singleton_certificate(3,1)-6.2602765472967556)<1e-13
assert F(71,510)-F(41,25500)==F(3509,25500)
assert F(12,25)-F(4,9)==F(8,225)
assert F(4,9)-F(441,1000)==F(31,9000)

# Independent closed forms, including equal losses and a lone top loss.
for n in [2,3,5,10,25]:
    for b in [.1,.5,1]:
        assert abs(solve_screening([0]*(n-1)+[b]).q-b/2)<2e-12
        assert abs(solve_screening([0]+[b]*(n-1)).q-(n-1)*b/n)<2e-12

# Verify that the plotted count classifications hold at every support endpoint.
# The relevant expressions are monotone in x and concave/monotone in d, as proved.
def g(d,x): return 1+d*x-d*d
for variance in [0,.01]:
    for d in [.9,1.1]:
        assert g(d,.8)+2*fee3(.8,1,variance)-2.8*d > 0
        assert g(d,1)+3*fee3(.8,1,variance)-4*2.8*d < 0
        for t in [.8,2/3]:
            assert g(d,t)+fee3(t,1,variance)>0
            assert g(d,1)+2*fee3(t,1,variance)-10*d<0
for eta in [F(1,10),F(1,2),F(9,10)]:
    lower,upper=1/(1+eta),1/(2*eta)
    assert lower<upper
    gamma=(lower+upper)/2
    delta=eta*gamma
    assert F(1,4)-delta/2>0 and 2*delta*(1-delta)<F(1,2)
print("PASS integrated high-precision values, exact fractions, independent closed forms and plotted support events")
