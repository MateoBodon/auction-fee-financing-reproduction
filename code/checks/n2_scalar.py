import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work/reproduction/checks'
OUT.mkdir(parents=True, exist_ok=True)
from decimal import Decimal as D, getcontext
getcontext().prec=80
h=lambda t:2/(1-t)-2-t
hp=lambda t:2/(1-t)**2-1
J=lambda t:h(t)+t/hp(t)
e=lambda t:t*t/(1-t)
v=lambda t:1-t*t-(t/hp(t))**2
def root(f,a,b):
 fa=f(a);fb=f(b); assert fa*fb<0
 for _ in range(300):
  m=(a+b)/2;fm=f(m)
  if fm==0:return m
  if fa*fm<0:b=m
  else:a=m;fa=fm
 return (a+b)/2
m=root(lambda t:v(t)-D('.5'),D('.69'),D('.71'))
rows=[]
for L in [D(12)/5,D(5)]:
 t=root(lambda t:J(t)-L,D('.5'),D('.8'))
 rows.append(dict(L=str(L),interior_threshold=str(t),interior_fee=str(e(t)),interior_success=str(v(t)),singleton_fee='0.5',singleton_success='0.5',optimal_branch='interior' if v(t)>D('.5') else 'singleton'))
out=dict(scope='Deterministic-size uniform analytic benchmark only; no empirical or continuous-size validation',digits=getcontext().prec,crossover_threshold=str(m),crossover_leakage=str(J(m)),fee_before_drop=str(e(m)),fee_after_drop='0.5',success_at_crossover=str(v(m)),equation_residual=str(v(m)-D('.5')),witnesses=rows)
(OUT/'n2_scalar.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
