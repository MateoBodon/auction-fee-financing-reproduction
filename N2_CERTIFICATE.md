# A continuous-cutoff check for Figure 2

Under full financing the optimal fee falls from about **1.69949 to 0.5**
as leakage passes **4.13720**. At the switch, the higher cutoff preserves some
two-entrant successes. The lower cutoff maximizes the probability of exactly
one entrant. Both succeed half the time. Above the switch, preserving pairs
cannot offset the loss from fewer entries.

This supplement checks the **deterministic, two-uniform-bidder** objective in
[`auction.py`](code/auction.py). OpenAI Codex contributed the alternate
derivation, implementation and tests against version 1.0.0 of Mateo Bodon's
public reproduction materials. The derivation takes the objective as given.
It establishes no empirical effect or priority claim.

## Run the checks

```sh
python3 code/checks/n2_global.py
python3 code/checks/test_n2_global.py -v
```

The checker reads table decimals as exact fractions. It uses only the
standard library and does not import the policy solver. One separate
regression test calls that solver to check its rounding convention.

The checks cover three tables in `figures/`.

- [`crossover_values.csv`](figures/crossover_values.csv) covers six positive financing shares. The true switch lies within $10^{-15}$ of the listed leakage and $5\cdot10^{-15}$ of the listed cutoff.
- [`financing_policies.csv`](figures/financing_policies.csv) covers 964 listed inputs. At each one, no cutoff in $[0,1]$ improves success by $10^{-24}$ or more over the stored cutoff.
- [`financing_policy_values.csv`](figures/financing_policy_values.csv) covers 301 inputs. At each one, the stored interior candidate is within $10^{-24}$ of the best pair expression. The checker separately evaluates the fixed cutoff $1/2$.

Displayed probabilities, fees and retention losses are checked to absolute
error below $10^{-15}$ at the recorded cutoffs. The smaller $10^{-24}$ bound
concerns **success recomputed from the cutoff**, since the loss from a small
error near a smooth maximum can be quadratic. It says nothing about the
number of accurate digits in a printed probability or about unlisted inputs.

## Why the fee falls

Let $q$ be the share of fees available to cover losses ($0\le q\le 1$),
$t$ the nonentry probability ($0\le t\le 1$) and $L\ge 0$ leakage. The
tables call $q$ `theta`. For $t<1$ write

$$
\begin{aligned}
 f(t)&=\frac{t^2}{1-qt}, & h(t)&=t+2qf(t),\\
 A(t)&=2t(1-t), & B_L(t)&=1-t^2-(L-h(t))_+^2.
\end{aligned}
$$

Here $f$ is the fee and $u_+=\max(0,u)$. A single entrant always succeeds
in this example. Two bidders enter with probability $(1-t)^2$. Of **all**
auctions, the share with two entrants that fail is $g^2$, where
$g=\min(1-t,(L-h(t))_+)$. Thus the probability of success is

$$
S_L(t)=\underbrace{2t(1-t)}_{\text{one entrant}}
       +\underbrace{(1-t)^2-g^2}_{\text{two entrants who succeed}}
       =\max(A(t),B_L(t)).
$$

In particular, $B_L$ is a candidate for **total** success. The pair
contribution alone is $S_L-A$. At the full-financing switch the high
cutoff is about 0.70639, so the singleton contribution is about 0.4148.
Subtracting it from 0.5 gives the 0.0852 pair contribution in the README.
At a cutoff of 0.5 the singleton term alone reaches 0.5.

A cutoff of one gives zero success, including
the limiting case $q=1$. The singleton term $A$ peaks at $1/2$ with value
$1/2$. The candidate $B$ can exceed that value only for
$t<r=1/\sqrt{2}$. On this interval it does so precisely when

$$
 L<C(t)=h(t)+\sqrt{1/2-t^2}.
$$

Consequently the switch leakage is $L_*=\max_{0\le t\le r}C(t)$.
For $q>0$, $h'(t)=2/(1-qt)^2-1$. Thus $C$ increases through $1/2$,
because $t/\sqrt{1/2-t^2}\le1$ up to that point and $h'(1/2)>1$.
Near $r$ the derivative of the square root tends to minus infinity.
Every maximizer is interior and strictly above $1/2$.

To see why only one such maximizer exists, clear the level $v$ in the
unclipped squared gap. With $a=L^2+v-1$, the result is the quartic

$$
\begin{aligned}
P_v(t)&=(v-1+t^2)(1-qt)^2+\big[L(1-qt)-t(1+qt)\big]^2\\
      &=a(1-qt)^2-2Lt+2t^2+2q^2t^3(L+t).
\end{aligned}
$$

If $a\ge0$, then $P_v''(t)=4+2q^2a+12q^2Lt+24q^2t^2\ge4$ on $[0,1]$.
At $v=1/2$ and $L=L_*$ this applies since $L_*\ge C(1/2)\ge1$.
On $[0,r]$ the polynomial is nonnegative and vanishes exactly at
maximizers of $C$. Strict convexity permits only one zero there.

Below $L_*$ the best success exceeds $1/2$, so every optimum maximizes
$B_L$. As leakage rises to $L_*$, these optima converge to the unique
maximizer of $C$ by continuity on $[0,r]$. At $L_*$ both this cutoff and
$1/2$ are optimal. Above it only $1/2$ remains optimal. Since the fee
increases with the cutoff, it drops at the switch.

At the higher switch cutoff $x$, singleton successes account for $2x(1-x)$
of all auctions. The share that succeeds with two entrants must therefore
be $1/2-2x(1-x)=2(x-1/2)^2$. This is exactly the loss from keeping that
cutoff once all pair successes disappear.

With **zero financing**
the maximizer of $C$ is $1/2$ itself and $t^*=\min(L/2,1/2)$ is continuous.

## How each finite check certifies all cutoffs

At any anchor $x$, the curvature bound gives

$$
P_v(t)\ge P_v(x)+P_v'(x)(t-x)+2(t-x)^2
       \ge P_v(x)-P_v'(x)^2/8 .
$$

If the right side is positive, then $B_L(t)<v$ wherever $h(t)\le L$.
Where $h(t)>L$, moving down to the cutoff with $h=L$ raises $1-t^2$
and leaves the positive-part gap zero. This proves the same bound there.
A cap of at least $1/2$ also bounds the singleton term. On the singleton
plateau the switch certificate applies by monotonicity in $L$.

For a listed switch $(x,L_0)$, set $e=10^{-15}$. The code exhibits success
above $1/2$ at $L_0-e$ and proves a strict pair cap of $1/2$ at $L_0+e$.
The true switch is inside. At that switch $P_{1/2}'$ vanishes at the true
pair cutoff. The code bounds the derivative at $x$ throughout the leakage
interval using its exact quadratic expansion in $L-L_0$. Dividing its
absolute bound by four bounds the cutoff error. At leakage six each
reported switch cutoff has lost all pair successes. Since success at that
fixed cutoff decreases weakly with leakage and the optimum stays at $1/2$,
this achieves its worst retention loss over the singleton plateau.

## Rounding at the switch

A rounded switch can select a different fee with virtually identical success.
For $q=1/4$, version 1.0.0 returns the lower cutoff at binary64 leakage
`1.1874788030093104`. Evaluating the exact fractions represented by that input
and cutoff `0.6179270313338336` gives an advantage of about
$2.20\cdot10^{-16}$ for the higher cutoff. At full financing the direction
reverses. The higher cutoff at the rounded switch loses about
$2.53\cdot10^{-17}$ to the lower one. The [boundary test](code/checks/test_n2_global.py)
calls the original solver and checks both differences using exact fractions.

The dots in Figure 2(a) show the two optima at the **exact analytical tie**.
Each positive financing share uses a separate 181-point drawing mesh on
the rising branch. The 964-row bound concerns the CSV inputs only. Treat
`policy2` at a floating-point switch as a boundary convention.

The tests also reject a self-consistent but suboptimal row, displaced
switches on both sides, and an incorrect singleton-only reading of the
fixed cutoff at low leakage.
