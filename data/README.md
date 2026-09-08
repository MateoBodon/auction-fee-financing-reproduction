# Numerical values and supporting comparisons

All files contain generated model values. No empirical dataset or external data
download is required. The Python programs specify the inputs used to generate
these values.

## Reference calculations

The JSON files in `reference/` retain the scientific values and exact comparisons
used by the supporting programs. The standard runner compares the complete
scientific payload for `n2_scalar.json`, `n3_exact.json`,
`finite_n_screening.json`, `size_law_robustness.json` and
`singleton_leakage_boundary.json`. Generated source hashes are excluded from
these scientific comparisons. `objective_table_audit.json` records the supplied
table counts, summaries and four independent inventory integrals checked by the
optional objective-table audit.

## Printed and integrated objective comparison

The comparison uses the model and printed expressions identified in
*Optimal Bidder Selection in Clearing House Default Auctions*, FEDS
2023-033r1, August 28, 2024. The precise source URL is recorded in
`objective_comparison/results.json`. No source PDF or third-party program is
bundled. `code/numerical/compare_objectives.py` implements the stated comparison;
`code/numerical/audit_objective_tables.py` checks the supplied tables and four
independent integrals.

The design fixes `R=1`, `beta=0.1`, `N=10`, `Q=2`, and exponential rate
parameters `lambda_F=lambda_G=1`. Leakage takes the five values
`0.1, 0.3, 0.5, 0.7, 0.9`; fees run from `0` to `1` in steps of `0.01`.

| File in `objective_comparison/` | Contents |
|---|---|
| `cutoffs.csv` | 101 implementing cutoffs and residual checks, one per fee |
| `grid.csv` | 505 fee/leakage cells comparing the printed and integrated objectives |
| `sampling.csv` | Nine comparison cells using one million common draws, PCG64 seed `20260907` |
| `results.json` | Parameters, sampling design, numerical validation and grid summaries |

The seed is a fixed computational input. NumPy and SciPy versions in the result
file identify the numerical environment.
The quadrature errors are numerical estimates, not rigorous interval bounds.
The grid does not establish a continuous optimum, and the printed-expression
comparison does not reproduce the source paper's figures. The source's direct
sampling appears to use the correct exact-entry selection. The comparison does
not refute the source's positive-fee theorem or its comparative statics.

The supplied results report no empirical effect or implemented policy impact.
See [REPRODUCE.md](../REPRODUCE.md) for the optional audit and full replay commands.
