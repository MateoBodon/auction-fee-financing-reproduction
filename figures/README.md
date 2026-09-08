# Reading and reproducing the figures

The figures evaluate analytical policies and model economies from the article.
They contain no empirical estimates or fitted parameters. The proofs establish
the global policy comparisons; the plots illustrate their economic meaning.

1. `screening_exponential.pdf`: the optimal nonentry probability and implementing
   fee for iid exponential surplus with mean one, no size uncertainty, and
   deterministic loss gamma times (k-1)^2 when k bidders enter. The separate
   curves use 2, 3, 5 and 10 potential bidders. The screening theorem orders each
   curve as leakage changes; it does not assert an ordering across bidder counts.
2. `financing_switch.pdf`: optimal fees for four financing shares in the
   deterministic two-uniform-bidder model, followed by the full-financing success
   comparison. Isolated points at a switch are distinct global optima. The fixed
   cutoff 1/2 can preserve some pair successes at low leakage; its success is
   not always the singleton probability 1/2.
3. `entrant_count_comparison.pdf`: outcome probabilities at two fixed cutoffs
   with three iid uniform bidders and full financing. The cutoff 4/5 gives a
   feasible lower-leakage example; it is not an identified optimum. The cutoff
   2/3 is the unique higher-leakage optimum. The classifications hold for every
   independent mean-one size law on [0.9,1.1]; the associated fee data use the uniform
   member of that class.

The first figure measures the fee in units of mean surplus. Fees in Figure 2 and the associated Figure 3 data are relative to initial
resources R=1. Success and entry components are
probabilities, displayed as percentages where indicated. Line styles, hatching
and captions make the comparisons understandable without relying only on color.

The supplied data record the drawing coordinates and associated model values:

- `screening_exponential.csv` records bidder count, leakage, nonentry probability,
  surplus cutoff, implementing fee, success and the numerical root bracket.
- `financing_policies.csv` records financing share, leakage, optimal cutoff,
  implementing fee and success along the displayed policy curves.
- `financing_policy_values.csv` records the interior cutoff and its success,
  together with success at the fixed cutoff 1/2 under full financing.
- `crossover_values.csv` records the switch cutoff, leakage, two optimal fees
  and maximal retention regret for each supplied positive financing share.
- `entrant_count_comparison.csv` records the two cutoffs, their fees and success,
  plus the no-entry, successful-singleton, successful-pair and failed-entry
  components that partition outcomes.
- `scalar_values.json` records the three-bidder singleton sufficient threshold
  and the uniform-size singleton fee.

The root [reproduction guide](../REPRODUCE.md) explains figure regeneration
and comparison with the supplied coordinates.
