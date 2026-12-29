<a name="numerical-values-and-supporting-comparisons"></a>

# Conditioning on the number of entrants

In this ten-bidder calculation, the fee that maximizes success on
the grid depends on how the model counts entrants. At leakage 0.1,
the printed expression favors a fee of **0.10**. Conditioning on
the exact number who enter favors **0.08**. The effect on success
is small when both fees are evaluated the same way.

| Fee | Printed | Exact count |
|---:|---:|---:|
| 0.08 | 87.447% | 89.087% |
| 0.10 | 87.608% | 88.962% |

Read down the last column to compare the policies. The gain from
changing the fee is about **0.125 percentage points**. Reading
across a row instead measures how the two formulas evaluate the
*same* policy. The [grid](objective_comparison/grid.csv) records
the probabilities before rounding.

## Printed and integrated objective comparison

The source is Rodney Garratt, David Murphy, Travis Nesmith and
Xiaopeng Wu, [*Optimal Bidder Selection in Clearing House Default
Auctions*](https://www.federalreserve.gov/econres/feds/files/2023033r1pap.pdf),
FEDS 2023-033r1, August 28, 2024. The comparison uses the expressions
in equations (18) and (21) and the parameter grid in Section 6.

For a given default inventory, let $p$ be the probability that one
bidder enters and $u$ the probability that the bidder both enters
and meets the success threshold. Thus $0\le u\le p$. For $k$ independent
draws with event probability $z$, the probability of at least one
such event is $h_k(z)=1-(1-z)^k$.

- The printed ratio $h_k(u)/h_k(p)$ conditions on at least one of
  $k$ draws entering.
- Given **exactly** $k$ entrants, each of those entrants meets the
  threshold with probability $u/p$. The probability that at least
  one does is $h_k(u/p)$.

The two formulas agree for $k=1$ and when everyone enters. With
several entrants and selective entry, the order of conditioning
matters. The [comparison program](../code/numerical/compare_objectives.py)
weights both expressions by the same entry counts and integrates
over default inventory. The `correct` column uses the exact count.
A second calculation uses the joint probability term
$p^k-(p-u)^k$ directly.

The source’s Section 6 sampling procedure appears to select exactly
the bidders who enter. This exercise compares formulas on a fixed
grid. It neither reproduces the source figures nor refutes the
positive-fee theorem or its comparative statics.

## Grid and sampling design

Resources are $R=1$, with $\beta=0.1$, $N=10$, $Q=2$ and
$\lambda_F=\lambda_G=1$. The grid combines leakage levels 0.1,
0.3, 0.5, 0.7 and 0.9 with fees from 0 to 1 in steps of 0.01.
For each leakage level the preferred fee remains positive under
both calculations. A grid maximum need not maximize success over
all possible fees. The quadrature errors are numerical estimates.

- [Cutoffs](objective_comparison/cutoffs.csv) give the entry
  probability, implementing cutoff and residual checks for each
  fee. At zero fee everyone enters.
- [Grid values](objective_comparison/grid.csv) give both objectives,
  the independent joint calculation and integration diagnostics for
  all 505 cells.
- [Sampling checks](objective_comparison/sampling.csv) use one
  million common model draws across nine cells. The generator is
  PCG64 with seed `20260907`. These simulated draws check the
  integration against a different calculation.
- [Results](objective_comparison/results.json) record the source,
  parameters, sampling design, NumPy and SciPy versions, validation
  results and fee comparisons.

The repository contains the calculations and generated values.
It bundles neither the source paper nor third-party code.

## Reference calculations

The standard auction run compares the scientific values in
[the two-bidder calculation](reference/n2_scalar.json),
[the three-bidder example](reference/n3_exact.json),
[finite-bidder screening](reference/finite_n_screening.json),
[size uncertainty](reference/size_law_robustness.json) and
[leakage with one entrant](reference/singleton_leakage_boundary.json).
It excludes source hashes from those comparisons. The manifest
checks the original files separately.

The optional [table audit](../code/numerical/audit_objective_tables.py)
checks the supplied comparison tables and evaluates four inventory
integrals independently. Two are the fees in the opening example.
Compare the [reference audit](reference/objective_table_audit.json)
with a [local audit or full replay](../REPRODUCE.md#objective-comparison).
