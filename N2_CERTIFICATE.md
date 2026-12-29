<a name="a-continuous-cutoff-check-for-figure-2"></a>

# The two-bidder fee switch

An auctioneer can guarantee at least a 50% chance of success by
setting a fee that each bidder accepts half the time. At some
leakage levels a higher fee does better because it can cover
losses when both bidders enter. At the switch, those extra
successes just offset the cost of discouraging entry. The two fees tie. Any further rise in leakage
favors the lower fee.

The argument below takes the objective in [`auction.py`](code/auction.py)
as given. Auction size is fixed and the two potential bidders draw
independent uniform values. First we locate the switch for any positive
financing share. Then we bound how much a reader could improve on the
cutoffs in the [Figure 2 tables](figures/README.md#figure-2-financing).

<a name="why-the-fee-falls"></a>

## Entry and success

Let $t$ be the probability that a bidder stays out, $L\ge 0$ the leakage
level and $q$ the share of fees that can cover losses. Both $q$ and $t$
lie in $[0,1]$. The tables call $q$ `theta`. In units of initial resources,
the fee that implements $t<1$ is

$$
f(t)=\frac{t^2}{1-qt}.
$$

Exactly one bidder enters with probability $A(t)=2t(1-t)$, and that
auction always succeeds. Both enter with probability $(1-t)^2$.
To count the pairs that fail, write $h(t)=t+2qf(t)$ and
$u_+=\max(0,u)$. The interval of entering values that fall short
has length

$$
g=\min(1-t,(L-h(t))_+).
$$

A pair fails when both independent draws land in that interval. The
probability of such a failure across all auctions is $g^2$. Subtracting
it from the chance of any entry gives total success

$$
S_L(t)=1-t^2-g^2.
$$

This formula has two useful cases. If all pairs fail, only $A(t)$
remains. Otherwise use the uncapped shortfall to get

$$
B_L(t)=1-t^2-(L-h(t))_+^2.
$$

Together the cases give $S_L(t)=\max(A(t),B_L(t))$. The second
expression is a candidate for **total success**. To count successful
pairs alone, subtract $A(t)$ from $S_L(t)$. At $t=1$ nobody enters,
so success is zero even in the limiting case $q=1$.

## The switch to the single-entrant policy

The maximum of $A$ is $1/2$, attained only at $t=1/2$. To beat it,
$B_L$ requires $t<r=1/\sqrt{2}$. On that interval it beats $1/2$
exactly when $L<C(t)$, where

$$
C(t)=h(t)+\sqrt{1/2-t^2}.
$$

The switch therefore occurs at the maximum $`L_*`$ of $C$ on $[0,r]$.
For $q>0$, the derivative $h'(t)=2/(1-qt)^2-1$ exceeds one for $t>0$.
The slope lost to the square root, $t/\sqrt{1/2-t^2}$, stays at or
below one through $t=1/2$, then tends to infinity near $r$. Every
maximizer lies strictly between $1/2$ and $r$.

### Uniqueness of the higher cutoff

For a proposed success level $v$, put $a=L^2+v-1$ and $D=1-qt$.
Where $h(t)\le L$ and $t<1$, multiplying $v-B_L(t)$ by $D^2$
gives a polynomial

$$
\begin{aligned}
P_v(t)={}&(v-1+t^2)D^2\\
 &+[LD-t(1+qt)]^2.
\end{aligned}
$$

Expanding gives the form used in the [checker](code/checks/n2_global.py).

$$
\begin{aligned}
P_v(t)={}&aD^2-2Lt+2t^2\\
 &+2q^2t^3(L+t).
\end{aligned}
$$

Its second derivative is $4+2q^2a+12q^2Lt+24q^2t^2$, at least
four on $[0,1]$ whenever $a\ge 0$. At $v=1/2$ and $`L=L_*`$ this
condition holds because $`L_*\ge C(1/2)\ge 1`$. On $[0,r]$ we have
$`h(t)\le C(t)\le L_*`$. Thus the polynomial is nonnegative there
and vanishes precisely at the maximizers of $C$. Strict convexity
rules out two such zeros. Call the unique higher cutoff $x$.

Below the switch the best success exceeds $1/2$, so all optimal
cutoffs maximize $B_L$. As $L$ rises to $`L_*`$, continuity on the
compact interval $[0,r]$ forces these cutoffs to converge to $x$.
At the switch exactly two cutoffs are optimal, $x$ and $1/2$.
Above it only $1/2$ remains. Since $f$ increases with $t$, the
optimal fee drops.

With **zero financing**, $C$ instead peaks at $1/2$ itself.
The optimal cutoff $\min(L/2,1/2)$ changes continuously.

## The loss from keeping the high fee

At the switch, $2x(1-x)$ of all auctions succeed with one entrant.
The share that succeeds with two is

$$
1/2-2x(1-x)=2(x-1/2)^2.
$$

Hold the high cutoff $x$ fixed. When $L\ge 1+2qf(x)$, the
shortfall interval reaches length $1-x$ and every pair fails.
From then on the share above is exactly the loss from keeping
the high fee. It is also the largest possible loss from this choice
above the switch, since the optimum stays at 50% and success at
a fixed cutoff cannot increase with leakage.

For [full financing](figures/crossover_values.csv), $x$ is about
0.70639. The high fee of about 1.69949 and the low fee of 0.5 tie
near $L=4.13720$. At that point one entrant contributes 41.48
percentage points and two entrants contribute 8.52 under the high
fee. The last pair success disappears near $L=4.399$. The
comparison at $L=6$ already reflects the full loss at all six
listed financing shares.

<a name="how-each-finite-check-certifies-all-cutoffs"></a>

## Bounding success over all cutoffs

Recomputing a listed policy’s success cannot tell us whether a
different fee would do better. Fix one row’s $q$ and $L$. For $a\ge0$
and any reference cutoff $x$, the curvature bound above gives
a quadratic lower bound for every $t$. Write $z=t-x$.

$$
\begin{aligned}
P_v(t)&\ge P_v(x)+P'_v(x)z+2z^2\\
      &\ge P_v(x)-P'_v(x)^2/8.
\end{aligned}
$$

If the last expression is positive, $B_L(t)<v$ wherever $h(t)\le L$.
For $h(t)>L$, reduce $t$ until $h=L$. That raises $1-t^2$ while
the shortfall stays zero, so the bound also covers the original
cutoff. The endpoint $t=1$ gives zero success. A level $v\ge1/2$
also bounds $A$. Once the switch is past, monotonicity in leakage
already gives the exact optimum of $1/2$.

### Locating a switch from rounded entries

For each recorded switch $(x,L_0)$, let $e=10^{-15}$. At $L_0-e$,
cutoff $x$ yields success above $1/2$. At $L_0+e$, the polynomial
bound puts $B_L$ strictly below $1/2$ everywhere. The true switch
lies between those two leakage levels.

At the true switch, $`P'_{1/2}`$ vanishes at the true higher cutoff.
The checker expands the derivative at the recorded $x$ as an exact
quadratic in $L-L_0$. Since $`P''_{1/2}\ge4`$, the cutoff error is at most one quarter
of the resulting upper bound on the derivative’s absolute value.

## Run the checks

From the repository root, use Python 3.12 with assertions enabled.

```sh
python3 code/checks/n2_global.py
python3 \
  code/checks/test_n2_global.py -v
```

The checker reads decimal entries as exact fractions and uses only
the standard library. It does not call the original policy solver.

- [Six switch points](figures/crossover_values.csv). The leakage
  error is below $10^{-15}$ and the higher cutoff error below
  $5\cdot10^{-15}$.
- [964 policies](figures/financing_policies.csv). At each recorded
  input, no cutoff in $[0,1]$ can improve success by $10^{-24}$ or more.
- [301 comparisons](figures/financing_policy_values.csv). Each interior
  candidate comes within $10^{-24}$ of the maximum of $B_L$.
  The checker evaluates the fixed cutoff $1/2$ separately. That cutoff
  can preserve successful pairs at low leakage.

The tighter tolerance concerns **success recomputed from a cutoff**.
Near a smooth maximum, the loss can be quadratic in the cutoff error.
The checker allows absolute error below $10^{-15}$ in the printed
probabilities, fees and retention losses at the recorded cutoffs.
These numerical bounds apply only at the listed inputs.

## Rounding at the switch

The exact tie in Figure 2(a) appears as two dots at the same leakage
level. A rounded input can favor one fee. At $q=1/4$, the original
`policy2` solver chooses the lower cutoff at binary64 leakage
`1.1874788030093104`. Evaluating the exact fractions represented by
that input and the higher cutoff `0.6179270313338336` gives the
higher cutoff an advantage of about $2.20\cdot10^{-16}$ in success.
At full financing the rounded switch instead favors the lower
cutoff by about $2.53\cdot10^{-17}$.

The [boundary test](code/checks/test_n2_global.py) calls the solver
and verifies both differences. Other tests reject a consistent but
suboptimal row, a switch displaced in either direction and an
incorrect assumption that the fixed cutoff always loses every pair.
The original plot uses a separate 181-point mesh on the rising
branch for each positive share. The 964-row bound covers the CSV
inputs only.

Codex contributed this alternative derivation, implementation and
tests using Mateo Bodon’s public 1.0.0 reproduction materials for
*When Entry Fees Finance Auction Losses*.
