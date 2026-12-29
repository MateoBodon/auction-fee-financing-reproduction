<a name="reading-and-reproducing-the-figures"></a>

# Entry, financing and the probability of success

The three figures separate two jobs an entry fee can do. It can
discourage bidders from entering, and it can pay for losses. The
distinction matters when one bidder is enough for the auction to
succeed. Start with [Figure 2](#figure-2-financing) for the fee switch.

## Figure 1. Screening alone

![The nonentry probability and fee rise with leakage along each curve for 2, 3, 5 and 10 potential bidders.](screening_exponential.png)

Here fees only affect entry. With five potential bidders, raising
leakage from 1 to 2 raises the optimal probability of staying out
from about 70% to 76%. The fee that produces that response rises
from 0.30 to 0.49 in units of mean surplus.

Read each curve from left to right. The screening theorem describes
how the optimum changes with leakage for a fixed bidder count. It
does not rank economies with different numbers of bidders.

Surpluses are independent exponential draws with mean one, size
is fixed, and the loss with $k$ entrants is $\gamma(k-1)^2$.
Here $\gamma$ is leakage. The [screening table](screening_exponential.csv)
gives bidder count, leakage, nonentry probability (`q`), surplus
cutoff, fee, success and the numerical root bracket.
[Open the vector figure](screening_exponential.pdf).

## Figure 2. Financing

![The optimal fee jumps down at positive financing shares. Under full financing, the two success curves cross at 50% near leakage 4.137.](financing_switch.png)

Two bidders draw independent uniform values and auction size is
fixed. The auctioneer can use a share $\theta$ of fees to cover
losses. Fees in this figure and the next use initial resources
$R=1$ as the unit.

**Panel (a)** shows the fee. Each vertical pair of dots gives two
optimal fees at the same analytical switch. The rounded plotting
coordinate can slightly favor either fee. The curve for $\theta=0$
has no jump.

**Panel (b)** compares success at full financing. The fixed cutoff
$1/2$ yields 75% success at zero leakage. One entrant accounts for
50 percentage points and two entrants for the remaining 25. At
leakage 2 the same cutoff has lost all pair successes. The other
curve adjusts the cutoff to preserve some of them. At leakage 4
it still gives 50.89% success, but at 4.2 it gives only 49.60%.

The downward curve past the crossing follows an **adjustable**
cutoff. The [cost of keeping the higher fee](../README.md#the-cost-of-keeping-the-higher-fee)
holds the switch cutoff **fixed**. At leakage 6 those choices give
40.44% and 41.48% success respectively. The optimal fee at that
point gives 50%.

- [Optimal policies](financing_policies.csv) list the financing share
  (`theta`), leakage, cutoff, fee and success at 241 equally spaced
  inputs per share. Panel (a) uses a separate 181-point mesh on each
  rising branch with positive financing. The [cutoff proof](../N2_CERTIFICATE.md)
  bounds the CSV inputs. The [overview chart](../docs/fee-switch.svg)
  uses the full-financing CSV samples and the two switch limits.
- [Policy values](financing_policy_values.csv) give the interior
  cutoff and both success curves in panel (b).
- [Switch values](crossover_values.csv) give the leakage threshold,
  higher cutoff, both fees and maximum loss from keeping the higher
  fee for each of six positive financing shares.

[Open the vector figure](financing_switch.pdf).

## Figure 3. Three potential bidders

![At leakage 2.8 the higher fee succeeds in 48% of auctions, including 9.6% with two entrants. At leakage 10 the successful pairs disappear, leaving 38.4%. The other policy succeeds in 44.4% in both cases.](entrant_count_comparison.png)

With three independent uniform bidders and full financing, a cutoff
of $4/5$ leaves more than half of all auctions empty. At leakage 2.8,
successes with two entrants still make this fee preferable to the
one that maximizes the chance of one entrant. The higher fee is a
feasible comparison. The figure does not establish its optimality.

At leakage 10 the same fee loses every pair success. The cutoff
$2/3$ now uniquely maximizes success. Both panels use the same
classification of outcomes for any independent size distribution
with mean one and support in $[0.9,1.1]$. The fee values use the
uniform distribution on that interval.

The [outcome table](entrant_count_comparison.csv) records both
cutoffs, fees and success probabilities. No entry, one successful
entrant, two successful entrants and failure after entry partition
each bar. The [scalar values](scalar_values.json) include the fee
for cutoff $2/3$ under uniform size and a sufficient leakage bound
for the single-entrant policy. That bound need not be the first
leakage level where the policy wins.

[Open the vector figure](entrant_count_comparison.pdf) or
[rebuild all three figures](../REPRODUCE.md#regenerate-the-original-figures).
