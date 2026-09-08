"""Exact scalar checks of the N=3 singleton illustration, without fee search."""
from fractions import Fraction as F
from decimal import Decimal,localcontext
a,b=F(9,10),F(11,10)
mean=(a+b)/2; second=(a*a+a*b+b*b)/3
G=1+a-a*a
assert mean==1 and second==F(301,300) and G==F(109,100)
# N>=2 implies t_s>=1/2; g decreases in d on this fixed support.
assert 1+b*F(1,2)-b*b==F(17,50)>0
positive_at_zero=((F(1)-F(1,3))-(a-a**3/3))/(b-a)
assert positive_at_zero==F(29,600)>0
N=3; ts=F(2,3); Bs=ts**2
moment=1+ts*mean-second
assert Bs==F(4,9) and moment==F(199,300)
assert Bs*moment/(1-Bs)==F(199,375)
assert Bs*moment==F(199,675)
# z=r_c^(N-1)=(5/9)^(2/3); invert gamma=(G/a)(1+z)/(1-z).
# An exact rational polynomial sign brackets the stated threshold.
def polynomial(gamma):
 return 81*(90*gamma-109)**3-25*(90*gamma+109)**3
lo,hi=F(626027,100000),F(626029,100000)
assert polynomial(lo)<0<polynomial(hi)
for _ in range(80):
 mid=(lo+hi)/2
 if polynomial(mid)<0: lo=mid
 else: hi=mid
assert polynomial(lo)<0<polynomial(hi)
def dec(x):
 with localcontext() as ctx:
  ctx.prec=45
  return str(Decimal(x.numerator)/Decimal(x.denominator))
print('gamma threshold lower',dec(lo))
print('gamma threshold upper',dec(hi))
print('PASS: singleton feasibility, explicit moment fee, and exact threshold bracket.')
