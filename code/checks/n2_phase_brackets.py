"""Exact rational brackets for the single deterministic regime crossover."""
from fractions import Fraction as F
from decimal import Decimal, getcontext
getcontext().prec=40
lo=F('0.70639049757275394')
hi=F('0.70639049757275395')
def polynomial(t):
    return (1-2*t*t)*(1+2*t-t*t)**2-2*t*t*(1-t)**4
def fee(t): return t*t/(1-t)
def crossover(t):
    hp=(1+2*t-t*t)/(1-t)**2
    return t+2*fee(t)+t/hp
assert polynomial(lo)>0 and polynomial(hi)<0
def dec(x): return str(Decimal(x.numerator)/Decimal(x.denominator))
print('threshold bracket:',dec(lo),dec(hi))
print('leakage bracket:',dec(crossover(lo)),dec(crossover(hi)))
print('fee bracket:',dec(fee(lo)),dec(fee(hi)))
print('exact polynomial signs: positive, negative')
