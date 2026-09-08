"""FEDS2023.033r1 analytic-objective comparison for Appendix F.

No figure reproduction is claimed. Output uses work/reproduction/objective_comparison.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import warnings

import numpy as np
import scipy
from scipy.integrate import quad, IntegrationWarning
from scipy.optimize import brentq
from scipy.special import gammainc

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work/reproduction/objective_comparison'
OUT.mkdir(parents=True, exist_ok=True)
R, BETA, N, Q = 1.0, 0.1, 10, 2
GAMMAS = (0.1, 0.3, 0.5, 0.7, 0.9)
FEES = tuple(j / 100 for j in range(101))
DMAX = 45.0
TAIL = math.exp(-DMAX)
SEED, MC_N, CHUNK = 20260907, 1_000_000, 100_000
MC_GAMMAS, MC_FEES = (0.1, 0.5, 0.9), (0.0, 0.5, 1.0)


def laplace_cdf(x: float) -> float:
    return 0.5 * math.exp(x) if x < 0 else 1.0 - 0.5 * math.exp(-x)


def inverse_phi(x: float, e: float, gamma: float, k: int) -> float:
    """Unique positive default inventory with phi_k(d)=x, cancellation-safe."""
    v = x + gamma * (k - 1) ** Q / (2 * BETA)
    a = (R + k * e) / BETA
    root = math.hypot(v, math.sqrt(a))
    return a / (root + v) if v >= 0 else root - v


def phi(d: float, e: float, gamma: float, k: int) -> float:
    return (R + k * e) / (2 * BETA * d) - d / 2 - gamma * (k - 1) ** Q / (2 * BETA)


def entry_expectation(s: float, e: float) -> float:
    # Exact incomplete-gamma moments of exponential density on [0,b].
    b = inverse_phi(s, e, 0.0, 1)
    i0 = -math.expm1(-b)
    i1 = float(gammainc(2, b))
    i2 = 2 * float(gammainc(3, b))
    return (R + e) * i0 - 2 * BETA * s * i1 - BETA * i2


def entry_rhs(s: float, e: float) -> float:
    # Survival computed independently rather than subtracting a near-one CDF.
    surv = 0.5 * math.exp(-s) if s >= 0 else 1.0 - 0.5 * math.exp(s)
    return surv ** (N - 1) * entry_expectation(s, e)


def cutoff(e: float) -> dict:
    if e == 0:
        return dict(fee=e, cutoff=None, entry_probability=1.0,
                    root_residual=0.0, independent_integral_residual=0.0,
                    entry_quadrature_error=0.0, bracket_low=None, bracket_high=None)
    lo, hi = -1.0, 1.0
    while entry_rhs(lo, e) < e:
        lo *= 2
    while entry_rhs(hi, e) > e:
        hi *= 2
    s = brentq(lambda x: entry_rhs(x, e) - e, lo, hi, xtol=5e-15, rtol=1e-14)
    b = inverse_phi(s, e, 0.0, 1)
    integral, err = quad(lambda d: (R + e - BETA*d*d - 2*BETA*s*d)*math.exp(-d),
                         0.0, b, epsabs=2e-13, epsrel=2e-13, limit=300)
    p = laplace_cdf(s)
    return dict(fee=e, cutoff=s, entry_probability=p,
                root_residual=entry_rhs(s,e)-e,
                independent_integral_residual=(1-p)**(N-1)*integral-e,
                entry_quadrature_error=(1-p)**(N-1)*err,
                bracket_low=lo, bracket_high=hi)


def h(prob: float, k: int) -> float:
    if prob >= 1.0:
        return 1.0
    if prob <= 0.0:
        return 0.0
    return -math.expm1(k * math.log1p(-prob))


def objective(c: dict, gamma: float, mode: str, tol: float) -> tuple[float,float]:
    e, s, p = c['fee'], c['cutoff'], c['entry_probability']
    total = error = 0.0
    ks = (N,) if e == 0 else range(1,N+1)
    for k in ks:
        mass = 1.0 if e == 0 else math.comb(N,k)*p**k*(1-p)**(N-k)
        dcut = 0.0 if e == 0 else inverse_phi(s,e,gamma,k)
        # Below dcut success is certain conditional on this entry count.
        upper_plateau = min(dcut, DMAX)
        cond = -math.expm1(-upper_plateau)
        if dcut < DMAX:
            def integrand(d: float) -> float:
                q = min(p,laplace_cdf(phi(d,e,gamma,k)))
                probability = h(q/p,k) if mode == 'correct' else h(q,k)/h(p,k)
                return probability*math.exp(-d)
            # Tail-shape partitions prevent QUADPACK extrapolation roundoff on
            # a very narrow success region followed by a long negligible tail.
            boundaries = [dcut,DMAX]
            for x in (-40.,-20.,-10.,-5.,-2.,-1.,0.,1.,2.,5.,10.,20.,40.):
                dpoint=inverse_phi(x,e,gamma,k)
                if dcut < dpoint < DMAX:
                    boundaries.append(dpoint)
            boundaries=sorted(set(boundaries))
            for a,b in zip(boundaries,boundaries[1:]):
                v,er = quad(integrand,a,b,epsabs=tol,epsrel=tol,limit=300)
                cond += v
                error += mass*er
        total += mass*cond
    return total,error+TAIL


def independent_joint_objective(c: dict, gamma: float) -> tuple[float,float]:
    """Direct joint-count polynomial, integrated in exponential-quantile space.

    Independent of conditional-CDF arithmetic and density-in-d quadrature above.
    Implements equation C with p^k-(p-q)^k; u=G(d) is uniform on [0,1].
    """
    e,s,p = c['fee'],c['cutoff'],c['entry_probability']
    ks = (N,) if e == 0 else range(1,N+1)
    # A uniform-quantile tail has an immediate probability bound. Truncate
    # before machine-neighbor intervals at one and retain the bound in error.
    umax=1.0-1e-12
    breaks={0.0,umax}
    for k in ks:
        # Resolve narrow boundary layers in u as well as the density-space
        # implementation; otherwise adaptive nodes can miss a tiny tail bump.
        xs=[-40.,-20.,-10.,-5.,-2.,-1.,0.,1.,2.,5.,10.,20.,40.]
        if s is not None:
            xs.append(s)
        for x in xs:
            d=inverse_phi(x,e,gamma,k)
            u=-math.expm1(-d)
            if 0<u<umax:
                breaks.add(u)
    def integrand(u):
        d=-math.log1p(-u)
        ans=0.0
        for k in ks:
            q=min(p,laplace_cdf(phi(d,e,gamma,k)))
            weight=1.0 if e==0 else math.comb(N,k)*(1-p)**(N-k)
            ans+=weight*(p**k-(p-q)**k)
        return ans
    value,error=0.0,1.0-umax
    points=sorted(breaks)
    for a,b in zip(points,points[1:]):
        if b-a<1e-13:
            # Its probability contribution is bounded by interval length.
            error+=b-a
            continue
        try:
            v,err=quad(integrand,a,b,epsabs=2e-12,epsrel=2e-12,limit=300)
        except IntegrationWarning as exc:
            raise RuntimeError(f'joint integration failed at gamma={gamma}, e={e}, u=[{a},{b}]') from exc
        value+=v
        error+=err
    return value,error


def write_csv(filename: str, rows: list[dict]) -> None:
    with (OUT/filename).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)


def run() -> None:
    warnings.filterwarnings('error',category=IntegrationWarning)
    cutoffs=[cutoff(e) for e in FEES]
    write_csv('cutoffs.csv',cutoffs)
    print('Solved and independently checked 100 positive-fee cutoffs.',flush=True)
    grid=[]
    for gamma in GAMMAS:
        for c in cutoffs:
            vals={}
            for mode in ('correct','printed'):
                a,err=objective(c,gamma,mode,2e-11)
                tighter,tighter_err=objective(c,gamma,mode,2e-13)
                vals[mode]=tighter
                vals[mode+'_quadrature_error']=tighter_err
                vals[mode+'_tightening_delta']=abs(tighter-a)
                vals[mode+'_coarse_quadrature_error']=err
            joint,joint_err=independent_joint_objective(c,gamma)
            grid.append(dict(gamma=gamma,fee=c['fee'],**vals,
                             independent_joint=joint,independent_joint_quadrature_error=joint_err,
                             independent_joint_delta=abs(joint-vals['correct']),
                             correction=vals['correct']-vals['printed']))
        print(f'Integrated both objectives and joint-count check for gamma={gamma}.',flush=True)
    write_csv('grid.csv',grid)
    lookup={(r['gamma'],r['fee']):r for r in grid}
    summaries=[]
    for gamma in GAMMAS:
        rows=[r for r in grid if r['gamma']==gamma]
        best_c=max(rows,key=lambda r:r['correct'])
        best_p=max(rows,key=lambda r:r['printed'])
        def candidates(mode):
            best=max(rows,key=lambda r:r[mode])
            lower=best[mode]-best[mode+'_quadrature_error']
            return [r['fee'] for r in rows if r[mode]+r[mode+'_quadrature_error']>=lower]
        def gap(mode):
            ranking=sorted(rows,key=lambda r:r[mode],reverse=True)
            return ranking[0][mode]-ranking[1][mode]
        summaries.append(dict(gamma=gamma,
            correct_grid_fee=best_c['fee'],printed_grid_fee=best_p['fee'],
            correct_grid_argmax_candidates=candidates('correct'),
            printed_grid_argmax_candidates=candidates('printed'),
            correct_best_second_gap=gap('correct'),printed_best_second_gap=gap('printed'),
            correct_success=best_c['correct'],printed_success_at_printed_fee=best_p['printed'],
            correct_success_at_printed_fee=best_p['correct'],
            corrected_grid_regret=best_c['correct']-best_p['correct'],
            zero_fee_success=rows[0]['correct'],
            correct_gain_over_zero_fee=best_c['correct']-rows[0]['correct'],
            correct_fee_at_boundary=best_c['fee'] in (0.0,1.0),
            printed_fee_at_boundary=best_p['fee'] in (0.0,1.0),
            max_pointwise_correction=max(r['correction'] for r in rows)))
    print('Fixed grid selections complete. Starting nine prespecified sampling references.',flush=True)
    counts={(g,e):0 for g in MC_GAMMAS for e in MC_FEES}
    rng=np.random.Generator(np.random.PCG64(SEED))
    cut_lookup={c['fee']:c for c in cutoffs}
    for _ in range(MC_N//CHUNK):
        inventories=rng.laplace(0.0,1.0,size=(CHUNK,N))
        defaults=rng.exponential(1.0,size=CHUNK)
        for e in MC_FEES:
            s=cut_lookup[e]['cutoff']
            entered=np.ones_like(inventories,dtype=bool) if s is None else inventories<s
            k=entered.sum(axis=1)
            minimum=np.where(entered,inventories,np.inf).min(axis=1)
            for gamma in MC_GAMMAS:
                surplus=R+k*e-BETA*defaults*(2*minimum+defaults)-gamma*(k-1)**Q*defaults
                counts[(gamma,e)]+=int(np.count_nonzero((k>=1)&(surplus>=0)))
    mc=[]
    for (gamma,e),count in sorted(counts.items()):
        estimate=count/MC_N
        se=math.sqrt(estimate*(1-estimate)/MC_N)
        correct=lookup[(gamma,e)]['correct']
        printed=lookup[(gamma,e)]['printed']
        delta=estimate-correct
        mc.append(dict(gamma=gamma,fee=e,draws=MC_N,successes=count,estimate=estimate,
                       standard_error=se,correct=correct,printed=printed,
                       sampling_minus_correct=delta,sampling_minus_printed=estimate-printed,
                       correct_z=delta/se if se else None,
                       agreement_tolerance=6*se+1e-6,
                       agreement_pass=abs(delta)<=6*se+1e-6))
    write_csv('sampling.csv',mc)
    validation=dict(
        cells=len(grid),cutoffs=len(cutoffs),sampling_cells=len(mc),sampling_draws=MC_N,
        max_entry_root_residual=max(abs(c['root_residual']) for c in cutoffs),
        max_independent_entry_residual=max(abs(c['independent_integral_residual']) for c in cutoffs),
        max_entry_quadrature_error=max(c['entry_quadrature_error'] for c in cutoffs),
        max_objective_quadrature_error=max(r[m+'_quadrature_error'] for r in grid for m in ('correct','printed')),
        max_tightening_delta=max(r[m+'_tightening_delta'] for r in grid for m in ('correct','printed')),
        max_independent_joint_delta=max(r['independent_joint_delta'] for r in grid),
        max_independent_joint_quadrature_error=max(r['independent_joint_quadrature_error'] for r in grid),
        minimum_pointwise_correction=min(r['correction'] for r in grid),
        zero_fee_max_difference=max(abs(r['correction']) for r in grid if r['fee']==0),
        all_sampling_agree=all(r['agreement_pass'] for r in mc),
        max_sampling_abs_z=max(abs(r['correct_z']) for r in mc if r['correct_z'] is not None),
        all_objectives_probability_bounded=all(0<=r[m]<=1 for r in grid for m in ('correct','printed')),
        tail_probability_bound=TAIL,
        analytic_witness=dict(p=0.5,q=0.25,k=2,correct='3/4',printed='7/12',difference='1/6'),
        error_status='QUADPACK estimates plus independent-coordinate and tolerance checks; not rigorous interval certificates')
    assert validation['max_entry_root_residual']<1e-11
    assert validation['max_independent_entry_residual']<1e-11
    assert validation['max_tightening_delta']<1e-9
    assert validation['max_independent_joint_delta']<1e-9
    assert validation['minimum_pointwise_correction']>=-1e-12
    assert validation['zero_fee_max_difference']<1e-13
    assert validation['all_sampling_agree']
    assert validation['all_objectives_probability_bounded']
    result=dict(source=dict(title='Optimal Bidder Selection in Clearing House Default Auctions',
            version='FEDS 2023-033r1, August 28, 2024',
            url='https://www.federalreserve.gov/econres/feds/files/2023033r1pap.pdf'),
        parameters=dict(R=R,beta=BETA,N=N,Q=Q,lambda_F=1,lambda_G=1,gammas=GAMMAS,fees=FEES),
        sampling=dict(seed=SEED,generator='numpy.PCG64',draws=MC_N,chunk=CHUNK,
                      gammas=MC_GAMMAS,fees=MC_FEES),
        runtime=dict(numpy=np.__version__,scipy=scipy.__version__),
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        validation=validation,summary=summaries,
        limitations=['Fixed published grid only; no continuous optimum.',
            'Printed formula comparison is not a reproduction of the source figures.',
            'Source Section 6 direct sampling appears to use correct exact-entry selection.',
            'No refutation of positive-fee theorem or optimal-fee comparative statics is established.',
            'Stylized model only; no empirical effect or implemented policy recommendation.'])
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(validation=validation,summary=summaries),indent=2),flush=True)


if __name__=='__main__':
    run()
