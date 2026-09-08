"""Compare supplied results and four independent inventory-coordinate integrals."""
import csv, hashlib, json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'data/objective_comparison'
OUT = ROOT / 'work/reproduction/objective_audit'
OUT.mkdir(parents=True, exist_ok=True)
manifest = json.loads((ROOT/'SCIENTIFIC_MANIFEST.json').read_text())
EXPECTED = {Path(row['path']).name: row['sha256'] for row in manifest['files']
            if Path(row['path']).parent.as_posix() == 'data/objective_comparison'}
assert set(EXPECTED) == {'results.json', 'grid.csv', 'cutoffs.csv', 'sampling.csv'}
for filename,want in EXPECTED.items():
 assert hashlib.sha256((SRC/filename).read_bytes()).hexdigest()==want,filename
result=json.loads((SRC/'results.json').read_text())
def read_csv(filename):
 rows=list(csv.DictReader((SRC/filename).open()))
 for r in rows:
  for k,v in r.items():
   r[k]=None if v=='' else v=='True' if v in ('True','False') else float(v)
 return rows
grid=read_csv('grid.csv'); cut=read_csv('cutoffs.csv'); mc=read_csv('sampling.csv')
fees=[i/100 for i in range(101)]; gammas=[.1,.3,.5,.7,.9]
assert len(grid)==505 and len(cut)==101 and len(mc)==9
assert {(r['gamma'],r['fee']) for r in grid}=={(g,e) for g in gammas for e in fees}
assert [c['fee'] for c in cut]==fees
assert {(r['gamma'],r['fee']) for r in mc}=={(g,e) for g in (.1,.5,.9) for e in (0.,.5,1.)}
assert result['parameters']==dict(R=1.,beta=.1,N=10,Q=2,lambda_F=1,lambda_G=1,gammas=gammas,fees=fees)
assert result['sampling']==dict(seed=20260907,generator='numpy.PCG64',draws=1000000,chunk=100000,gammas=[.1,.5,.9],fees=[0.,.5,1.])
lookup={(r['gamma'],r['fee']):r for r in grid}; cutmap={r['fee']:r for r in cut}
def close(a,b): assert abs(a-b)<=2e-14,(a,b)
for r in grid:
 close(r['correction'],r['correct']-r['printed'])
 close(r['independent_joint_delta'],abs(r['independent_joint']-r['correct']))
 assert 0<=r['printed']<=r['correct']<=1
 if r['fee']==0: assert r['correction']==0
for c in cut[1:]:
 s=c['cutoff']; p=.5*math.exp(s) if s<0 else 1-.5*math.exp(-s)
 close(c['entry_probability'],p)
 assert c['bracket_low']<=s<=c['bracket_high']
 assert abs(c['root_residual'])<1e-11 and abs(c['independent_integral_residual'])<1e-11
assert cut[0]['cutoff'] is None and cut[0]['entry_probability']==1
assert all(cut[i]['entry_probability']>cut[i+1]['entry_probability'] for i in range(100))
summary=[]
for saved in result['summary']:
 g=saved['gamma']; rows=[r for r in grid if r['gamma']==g]
 winners={}
 for mode in ('correct','printed'):
  rank=sorted(rows,key=lambda r:r[mode],reverse=True); winners[mode]=rank[0]
  close(saved[mode+'_grid_fee'],rank[0]['fee'])
  close(saved[mode+'_best_second_gap'],rank[0][mode]-rank[1][mode])
  assert saved[mode+'_grid_argmax_candidates']==[rank[0]['fee']]
  assert not saved[mode+'_fee_at_boundary'] and 0<rank[0]['fee']<1
  # Every rival interval below winner, using recorded estimates only.
  assert all(rank[0][mode]-rank[0][mode+'_quadrature_error']>r[mode]+r[mode+'_quadrature_error'] for r in rank[1:])
 c,p=winners['correct'],winners['printed']; zero=lookup[g,0]['correct']
 checked=dict(correct_success=c['correct'],printed_success_at_printed_fee=p['printed'],
  correct_success_at_printed_fee=p['correct'],corrected_grid_regret=c['correct']-p['correct'],
  zero_fee_success=zero,correct_gain_over_zero_fee=c['correct']-zero,
  max_pointwise_correction=max(r['correct']-r['printed'] for r in rows))
 for key,value in checked.items(): close(saved[key],value)
 summary.append(dict(gamma=g,printed_fee=p['fee'],correct_fee=c['fee'],regret_percentage_points=100*checked['corrected_grid_regret'],gain_percentage_points=100*checked['correct_gain_over_zero_fee'],expected_entrant_increase=10*(cutmap[c['fee']]['entry_probability']-cutmap[p['fee']]['entry_probability'])))
for r in mc:
 assert r['draws']==1000000 and r['successes'].is_integer()
 estimate=r['successes']/r['draws']; se=math.sqrt(estimate*(1-estimate)/r['draws'])
 close(r['estimate'],estimate); close(r['standard_error'],se)
 for mode in ('correct','printed'):
  close(r[mode],lookup[r['gamma'],r['fee']][mode]);close(r['sampling_minus_'+mode],estimate-r[mode])
 close(r['correct_z'],(estimate-r['correct'])/se)
 close(r['agreement_tolerance'],6*se+1e-6)
 assert r['agreement_pass'] and abs(estimate-r['correct'])<=6*se+1e-6
checks_from_rows=dict(
 cells=len(grid),cutoffs=len(cut),sampling_cells=len(mc),sampling_draws=1000000,
 max_entry_root_residual=max(abs(c['root_residual']) for c in cut),
 max_independent_entry_residual=max(abs(c['independent_integral_residual']) for c in cut),
 max_entry_quadrature_error=max(c['entry_quadrature_error'] for c in cut),
 max_objective_quadrature_error=max(r[m+'_quadrature_error'] for r in grid for m in ('correct','printed')),
 max_tightening_delta=max(r[m+'_tightening_delta'] for r in grid for m in ('correct','printed')),
 max_independent_joint_delta=max(r['independent_joint_delta'] for r in grid),
 max_independent_joint_quadrature_error=max(r['independent_joint_quadrature_error'] for r in grid),
 minimum_pointwise_correction=min(r['correction'] for r in grid),
 zero_fee_max_difference=max(abs(r['correction']) for r in grid if r['fee']==0),
 all_sampling_agree=all(r['agreement_pass'] for r in mc),
 max_sampling_abs_z=max(abs(r['correct_z']) for r in mc),
 all_objectives_probability_bounded=all(0<=r[m]<=1 for r in grid for m in ('correct','printed')),
 tail_probability_bound=math.exp(-45))
for key,value in checks_from_rows.items():
 close(result['validation'][key],value)
print('Baseline hashes, all held rows, summaries and aggregate validation fields PASS.',flush=True)
from scipy.integrate import quad
# Independent integration over the winning minimum inventory, not default size.
# At s, exact-K joint minimum density = C(10,k)(1-p)^(10-k) k f(s)(p-F(s))^(k-1).
# Conditional success is G(dmax(s)), with dmax the positive surplus-quadratic root.
def independent_inventory(g,e):
 c=cutmap[e]; p=c['entry_probability']; upper=80 if e==0 else c['cutoff']
 total=error=0.
 for k in ([10] if e==0 else range(1,11)):
  weight=1. if e==0 else math.comb(10,k)*(1-p)**(10-k)
  def fun(s):
   F=.5*math.exp(s) if s<0 else 1-.5*math.exp(-s)
   f=.5*math.exp(-abs(s)); A=1+k*e; B=.2*s+g*(k-1)**2
   disc=math.sqrt(B*B+.4*A)
   d=2*A/(disc+B) if B>=0 else (disc-B)/.2
   return weight*k*f*max(0,p-F)**(k-1)*(-math.expm1(-d))
  points=sorted({-80.,upper,*[x for x in (-40.,-20.,-10.,-5.,-2.,-1.,0.,1.,2.,5.,10.,20.,40.) if -80<x<upper]})
  for a,b in zip(points,points[1:]):
   value,err=quad(fun,a,b,epsabs=1e-12,epsrel=1e-12,limit=200)
   total+=value;error+=err
 # Missing negative inventory event <=10 F(-80); positive tail minimum<=P(all>80).
 tail=5*math.exp(-80)+(0.5*math.exp(-80))**10 if e==0 else 5*math.exp(-80)
 return total,error+tail
checks=[]
for g,e in ((.1,.08),(.1,.10),(.9,.33),(.9,0.)):
 value,error=independent_inventory(g,e); stored=lookup[g,e]['correct']
 assert abs(value-stored)<1e-10
 checks.append(dict(gamma=g,fee=e,inventory_integral=value,stored=stored,absolute_difference=abs(value-stored),quad_estimate_plus_tail=error))
receipt=dict(status='PASS',source_hashes=EXPECTED,counts=dict(grid=len(grid),cutoffs=len(cut),sampling=len(mc)),
 summary=summary,minimum_best_second_gap=min(s[m+'_best_second_gap'] for s in result['summary'] for m in ('correct','printed')),
 maximum_sampling_absolute_z=max(abs(r['correct_z']) for r in mc),independent_inventory_integrals=checks,
 sampling_scope='Supplied sampling rows and code checked; random states not regenerated.',scope='Compares supplied sampling results and evaluates four independent inventory-coordinate integrals.')
(OUT/'objective_table_audit.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
