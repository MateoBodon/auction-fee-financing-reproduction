"""Exact rational verification of the predeclared N3 constructive inequalities.

This verifies scalar bounds in the analytic proof; it is not an optimizer,
simulation, fee grid, or economic parameter search. Standard library only.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work/reproduction/checks'
OUT.mkdir(parents=True, exist_ok=True)
A,B=F(9,10),F(11,10)
VAR=F(1,300)
LOW,HIGH=F(14,5),F(10)
M=F(109,100)
S=F(2,3)
LOW_BOUND,EXHIBIT,HIGH_BOUND=F(7,10),F(4,5),F(83,100)


def fee(t,theta,var):
    # Used only at the prespecified thresholds, where the report proves
    # the standalone option is positive over the entire D support.
    return t*t*(t-var)/(1-theta*t*t)


def pack(x):
    return dict(exact=str(x),decimal=float(x))


checks=[]


def check(name,lhs,relation,rhs):
    valid={'<':lhs<rhs,'>':lhs>rhs,'=':lhs==rhs}[relation]
    assert valid,name
    checks.append(dict(name=name,lhs=pack(lhs),relation=relation,rhs=pack(rhs),pass_=valid))


for var,label,left,right,maxgross in ((F(0),'deterministic',F(1),F(1),F(1)),
                                    (VAR,'uncertain',A,B,M)):
    e0s=fee(S,0,var)
    e1s=fee(S,1,var)
    e1low=fee(LOW_BOUND,1,var)
    e1x=fee(EXHIBIT,1,var)
    e1high=fee(HIGH_BOUND,1,var)
    # D-dependent gross surplus is 1+D*x-D^2. With x>=2/3, its
    # minimum on the frozen support occurs at D=right and x=2/3.
    check(label+'_singleton_positive_at_global_target',1+right*S-right*right,'>',F(0))
    check(label+'_theta0_multi_fails_at_low',1/left+1-left,'<',LOW)
    check(label+'_theta0_multi_fails_at_high',1/left+1-left,'<',HIGH)
    check(label+'_theta1_low_all_K2_fail_below_bound',maxgross+2*e1low,'<',LOW*left)
    check(label+'_theta1_low_all_K3_fail_below_bound',maxgross+3*e1low,'<',4*LOW*left)
    check(label+'_theta1_exhibit_all_K1_succeed',1+right*EXHIBIT-right*right+e1x,'>',F(0))
    check(label+'_theta1_exhibit_all_K2_succeed',
          1+right*EXHIBIT-right*right+2*e1x,'>',LOW*right)
    check(label+'_theta1_exhibit_all_K3_fail',maxgross+3*e1x,'<',4*LOW*left)
    check(label+'_theta1_high_all_K2_fail_below_bound',maxgross+2*e1high,'<',HIGH*left)
    check(label+'_theta1_high_all_K3_fail_below_bound',maxgross+3*e1high,'<',4*HIGH*left)
    check(label+'_strict_fee_drop_lower_bound',e1low,'>',e1s)

check('any_entry_above_high_bound_below_singleton_max',1-HIGH_BOUND**3,'<',F(4,9))
check('exhibit_probability',3*EXHIBIT*(1-EXHIBIT),'=',F(12,25))
check('exhibit_beats_all_low_thresholds',F(12,25)-F(4,9),'=',F(8,225))
check('low_threshold_policy_high_leakage_regret_bound',F(4,9)-3*LOW_BOUND**2*(1-LOW_BOUND),'=',F(31,9000))
check('any_entry_above_high_bound_below_low_boundary_singletons',1-HIGH_BOUND**3,'<',3*LOW_BOUND**2*(1-LOW_BOUND))
check('positive_option_sufficient_threshold', (B*B-1)/B,'=',F(21,110))
check('all_used_thresholds_option_positive',LOW_BOUND,'>',F(21,110))
check('theta0_uncertain_global_fee',fee(S,0,VAR),'=',F(199,675))
check('theta1_uncertain_high_global_fee',fee(S,1,VAR),'=',F(199,375))
check('theta1_uncertain_low_fee_lower_bound',fee(LOW_BOUND,1,VAR),'=',F(10241,15300))
check('theta1_uncertain_exhibit_fee',fee(EXHIBIT,1,VAR),'=',F(956,675))
check('theta0_uncertain_no_entry_endpoint',1-VAR,'=',F(299,300))

values={
    'uncertain_theta0_fee_both_leakage_levels':pack(fee(S,0,VAR)),
    'uncertain_theta1_high_fee':pack(fee(S,1,VAR)),
    'uncertain_theta1_low_optimal_fee_strict_lower_bound':pack(fee(LOW_BOUND,1,VAR)),
    'uncertain_theta1_fee_drop_strict_lower_bound':pack(fee(LOW_BOUND,1,VAR)-fee(S,1,VAR)),
    'deterministic_theta0_fee_both_leakage_levels':pack(fee(S,0,F(0))),
    'deterministic_theta1_high_fee':pack(fee(S,1,F(0))),
    'deterministic_theta1_low_optimal_fee_strict_lower_bound':pack(fee(LOW_BOUND,1,F(0))),
    'low_leakage_corrected_policy_gain_lower_bound_probability':pack(F(8,225)),
    'high_leakage_retained_low_threshold_regret_strict_lower_bound_probability':pack(F(31,9000))}
result=dict(scope='Scalar exact arithmetic for the analytic proof; no search or simulation',
            code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            number_of_checks=len(checks),all_pass=True,values=values,checks=checks)
(OUT/'n3_exact.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(number_of_checks=len(checks),all_pass=True,values=values),indent=2))
