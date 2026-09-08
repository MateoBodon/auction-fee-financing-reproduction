"""Exact polynomial identities for the independent N=3 cost-only theorem."""
from fractions import Fraction as F
# Sparse bivariate polynomials: key is (power of L, power of t).
def clean(p): return {k:v for k,v in p.items() if v}
def c(x): return clean({(0,0):F(x)})
def add(*ps):
 out={}
 for p in ps:
  for k,v in p.items(): out[k]=out.get(k,F(0))+v
 return clean(out)
def scale(p,x): return clean({k:v*F(x) for k,v in p.items()})
def sub(p,q): return add(p,scale(q,-1))
def mul(p,q):
 out={}
 for (a,b),x in p.items():
  for (i,j),y in q.items(): out[a+i,b+j]=out.get((a+i,b+j),F(0))+x*y
 return clean(out)
def power(p,n):
 out=c(1)
 for _ in range(n): out=mul(out,p)
 return out
def dt(p): return clean({(a,b-1):b*x for (a,b),x in p.items() if b})
def substitute_t(p,q):
 return add(*(scale(mul({(a,0):F(1)},power(q,b)),x) for (a,b),x in p.items()))
L={(1,0):F(1)}; t={(0,1):F(1)}; one=c(1)
low=add(one,scale(power(t,3),-1),scale(mul(t,power(sub(L,t),2)),-3),scale(power(sub(scale(L,4),t),3),-1))
low_expanded=add(one,scale(power(L,3),-64),scale(mul(power(L,2),t),45),scale(mul(L,power(t,2)),-6),scale(power(t,3),-3))
assert low==low_expanded
assert dt(low)==scale(mul(sub(t,scale(L,F(5,3))),add(t,scale(L,3))),-9)
central=add(one,scale(power(t,3),-1),scale(power(sub(scale(L,4),t),3),-1))
assert dt(central)==scale(mul(L,sub(scale(L,2),t)),24)
assert substitute_t(central,scale(L,2))==sub(one,scale(power(L,3),16))
mid=scale(mul(t,sub(sub(one,t),power(sub(L,t),2))),3)
assert dt(mid)==scale(mul(sub(t,scale(add(L,one),F(1,3))),sub(t,sub(L,one))),-9)
assert substitute_t(mid,scale(add(L,one),F(1,3)))==scale(mul(power(add(L,one),2),sub(c(5),scale(L,4))),F(1,9))
high=scale(mul(power(t,2),sub(one,t)),3)
assert dt(high)==scale(mul(t,sub(c(2),scale(t,3))),3)
assert substitute_t(high,c(F(2,3)))==c(F(4,9))
assert 1-16*F(1,4)**3==F(3,4)
assert (F(1,2)+1)**2*(5-4*F(1,2))/9==F(3,4)
assert (F(1)+1)**2*(5-4*F(1))/9==F(4,9)
print('PASS: N=3 pure-cost polynomial identities and branch continuity; no numerical grid.')

# The immutable numerical baseline is checked by the distribution manifest.
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
held = json.loads((ROOT/'data/reference/n3_exact.json').read_text())
assert held['all_pass'] and held['number_of_checks']==len(held['checks'])==34
assert len({r['name'] for r in held['checks']})==34
for row in held['checks']:
 left,right=F(row['lhs']['exact']),F(row['rhs']['exact'])
 assert float(left)==row['lhs']['decimal'] and float(right)==row['rhs']['decimal']
 assert {'<':left<right,'>':left>right,'=':left==right}[row['relation']] and row['pass_']
# Independent reconstruction from g(d,x) and the proved positive-option moments.
def gross(d,x): return 1+d*x-d*d
def funded_fee(t,v): return t*t*(t-v)/(1-t*t)
a,b=F(9,10),F(11,10); variance=(b-a)**2/12
small,exhibit,large,optimal=F(7,10),F(4,5),F(83,100),F(2,3)
low_gamma,high_gamma=F(14,5),F(10)
assert variance==F(1,300)
threshold=(b*b-1)/b
assert threshold==F(21,110) and min(small,exhibit,large,optimal)>threshold
summary={}
for label,left,right,v in [('deterministic',F(1),F(1),F(0)),('uncertain',a,b,variance)]:
 # g increases in x and decreases in d over the fixed support and x in [0,1].
 max_gross=gross(left,1)
 assert max_gross/left<low_gamma<high_gamma
 assert gross(right,optimal)>0
 fsmall,fexhibit,flarge,foptimal=[funded_fee(t,v) for t in (small,exhibit,large,optimal)]
 for k in (2,3):
  assert max_gross+k*fsmall < low_gamma*(k-1)**2*left
  assert max_gross+k*flarge < high_gamma*(k-1)**2*left
 assert gross(right,exhibit)+fexhibit>0
 assert gross(right,exhibit)+2*fexhibit > low_gamma*right
 assert max_gross+3*fexhibit < 4*low_gamma*left
 assert fsmall>foptimal
 summary[label]=dict(cost_only_fee=str(optimal*optimal*(optimal-v)),
  funded_high_fee=str(foptimal),funded_low_fee_strict_lower_bound=str(fsmall),
  funded_fee_drop_strict_lower_bound=str(fsmall-foptimal))
assert summary['uncertain']==dict(cost_only_fee='199/675',funded_high_fee='199/375',funded_low_fee_strict_lower_bound='10241/15300',funded_fee_drop_strict_lower_bound='10609/76500')
assert summary['deterministic']==dict(cost_only_fee='8/27',funded_high_fee='8/15',funded_low_fee_strict_lower_bound='343/510',funded_fee_drop_strict_lower_bound='71/510')
assert 1-large**3 < F(4,9)
assert 3*exhibit*(1-exhibit)==F(12,25)
assert F(12,25)-F(4,9)==F(8,225)
assert F(4,9)-3*small**2*(1-small)==F(31,9000)
assert 1-large**3<3*small**2*(1-small)
assert 1-variance==F(299,300)
print('PASS: 34 held rational relations; independent support and global-bound constants.')
print(json.dumps(summary,indent=2))
expected_values={
 'uncertain_theta0_fee_both_leakage_levels':F(199,675),
 'uncertain_theta1_high_fee':F(199,375),
 'uncertain_theta1_low_optimal_fee_strict_lower_bound':F(10241,15300),
 'uncertain_theta1_fee_drop_strict_lower_bound':F(10609,76500),
 'deterministic_theta0_fee_both_leakage_levels':F(8,27),
 'deterministic_theta1_high_fee':F(8,15),
 'deterministic_theta1_low_optimal_fee_strict_lower_bound':F(343,510),
 'low_leakage_corrected_policy_gain_lower_bound_probability':F(8,225),
 'high_leakage_retained_low_threshold_regret_strict_lower_bound_probability':F(31,9000)}
assert held['values'].keys()==expected_values.keys()
for name,value in expected_values.items():
 assert F(held['values'][name]['exact'])==value
 assert held['values'][name]['decimal']==float(value)
print('PASS: every held summary value matches the independently reconstructed constants.')
