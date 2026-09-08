"""Exact truncated rational series; no economic parameter grid or numerical solve."""
from fractions import Fraction as F
import json
from pathlib import Path
D=3
def c(x): return (F(x),F(0),F(0))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def neg(a): return tuple(-x for x in a)
def sub(a,b): return add(a,neg(b))
def mul(a,b): return tuple(sum(a[j]*b[i-j] for j in range(i+1)) for i in range(D))
def inv(a):
 assert a[0]
 b=[1/a[0]]
 for i in range(1,D): b.append(-sum(a[j]*b[i-j] for j in range(1,i+1))/a[0])
 return tuple(b)
def div(a,b): return mul(a,inv(b))
one=c(1); theta=(F(0),F(1),F(0)); t=(F(1,2),F(1,2),F(1,8))
u=sub(one,mul(theta,t)); fee=div(mul(t,t),u)
h=add(t,mul(c(2),mul(theta,fee)))
hp=sub(div(c(2),mul(u,u)),one)
j=add(h,div(t,hp))
v=sub(sub(one,mul(t,t)),mul(div(t,hp),div(t,hp)))
es=div(c(F(1,4)),sub(one,mul(c(F(1,2)),theta)))
regret=mul(c(2),mul(sub(t,c(F(1,2))),sub(t,c(F(1,2)))))
assert v==c(F(1,2))
assert j==(F(1),F(1,2),F(3,4))
assert sub(fee,es)==(F(0),F(1,2),F(3,4))
assert regret==(F(0),F(0),F(1,2))
# The theta=0 crossover residual 2t^2-1/2 has t-derivative 4t=2.
assert 4*F(1,2)==2
result={name:[str(x) for x in value] for name,value in dict(threshold=t,fee=fee,singleton_fee=es,fee_jump=sub(fee,es),leakage_crossing=j,peak_value=v,worst_retained_cutoff_regret=regret).items()}
print(json.dumps(dict(status='PASS',coefficients_through_order_two=result),indent=2))
