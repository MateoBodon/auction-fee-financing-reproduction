<a name="reproduction-instructions"></a>

# Reproducing the auction calculations

To check the fee switch, run the original policy calculations and
the independent cutoff bound. Both work offline with Python 3.12
and its standard library. Only the article plots and the separate
ten-bidder comparison need extra packages.

Use the repository root for every command. Leave assertions on
(omit `-O` and unset `PYTHONOPTIMIZE`). Run one copy of the program
at a time in each checkout.

## Standard checks

```sh
python3 code/reproduce.py
```

Open `work/reproduction/n2_global_brackets.stdout.txt` for the
full-financing cutoff, leakage and fee intervals. The switch lies
near leakage 4.13720. The separate `n2_global_certificate.stdout.txt`
in the same directory reports the bounds for all six shares, the
stored policies and the fixed-cutoff comparisons.

The runner executes 12 programs. It compares the scientific values
of [five reference calculations](data/README.md#reference-calculations)
exactly, excluding provenance hashes from those value comparisons.
The [manifest](SCIENTIFIC_MANIFEST.json) covers the complete files.

### From a result to its calculation

- **Two bidders.** [Scalar calculations](code/checks/n2_scalar.py)
  evaluate the switch. [Rational brackets](code/checks/n2_phase_brackets.py)
  isolate the full-financing solution. The
  [independent bound](code/checks/n2_global.py) tests all cutoffs
  at each supplied input. The [derivation](N2_CERTIFICATE.md)
  explains why a rounded switch may favor one of the two fees.
- **Financing assumptions.** The [small-share expansion](code/checks/small_share_series.py)
  checks the loss from retaining a policy when little revenue can
  cover losses. The [full-support example](code/checks/full_support_witness.py)
  checks the inequalities for one fixed distributional construction.
- **Three bidders.** The [exact calculation](code/checks/n3_exact.py)
  and [independent check](code/checks/n3_independent.py) verify
  the two leakage examples. The [reported values](code/verify_values.py)
  include the outcome classifications at the support endpoints.
- **Other bidder counts.** The [screening calculation](code/screening.py)
  solves for the optimal nonentry probability. The
  [finite-bidder checks](code/checks/finite_n_screening.py) include
  special cases with known solutions. A [separate bound](code/checks/singleton_certificate.py)
  gives a sufficient condition for the single-entrant policy.
- **Limits of the examples.** The
  [size-distribution checks](code/checks/size_law_robustness.py)
  and [single-entrant leakage example](code/checks/singleton_leakage_boundary.py)
  examine assumptions behind the comparisons.

To challenge the cutoff check itself, run the
[boundary tests](code/checks/test_n2_global.py).

```sh
python3 \
  code/checks/test_n2_global.py -v
```

One test supplies a cutoff with a correctly computed fee and
success probability. A nearby cutoff does better. The checker
must reject the row even though its arithmetic is consistent.

<a name="rebuild-the-readme-chart-and-explore-the-switch"></a>

## Compare the financing shares offline

```sh
python3 code/preview.py
```

Open `work/reproduction/financing.html` in a browser and keep
`fee-switch.svg` beside it. Expand a financing share to see what
fraction of auctions succeed with each entrant count at the tie.
Keeping the high fee until leakage 6 costs exactly the share of
auctions that succeeded with two entrants at the switch.

The [preview](code/preview.py) reruns the cutoff check and compares
the rebuilt SVG with the [supplied chart](docs/fee-switch.svg)
byte for byte. It joins full-financing samples up to the higher
switch fee and draws the low fee separately. The [article figure](figures/README.md#figure-2-financing)
uses different drawing points. The preview writes its own files
and leaves the main run’s receipt unchanged.

## Regenerate the original figures

Create a separate environment using the [pinned packages](requirements.txt).
Installation may need network access. The calculations run offline.

```sh
python3 -m venv .venv
py=.venv/bin/python
"$py" -m pip install \
  -r requirements.txt
"$py" code/reproduce.py \
  --plot-python "$py"
```

This repeats the standard checks and rebuilds the three figures in
`work/reproduction/figure_rebuild/figures/`. The
[plotting program](code/make_figures.py) uses
[the screening solver](code/screening.py) for Figure 1 and
[the auction policies](code/auction.py) for Figures 2 and 3.

Compare the [panels and parameters](figures/README.md) with the
six CSV and JSON files. The runner requires those coordinates and
model values to match byte for byte. It checks the PDF and PNG
names and headers and records the six image hashes. Different
plotting environments can produce different image bytes.

## Objective comparison

The [ten-bidder comparison](data/README.md) has its own fee grid
and entry rule. For a quick check of the supplied tables, use
the environment above.

```sh
py=.venv/bin/python
"$py" code/reproduce.py \
  --audit-numerical-python "$py"
```

This checks the stored results and independently integrates four
cases, including both fees at leakage 0.1 discussed in the guide.
Read `work/reproduction/objective_audit/objective_table_audit.json`
for the differences. The audit uses the supplied sampling rows.

To generate the model draws again and evaluate all 505 cells,
run the more expensive replay.

```sh
py=.venv/bin/python
"$py" code/reproduce.py \
  --numerical-python "$py"
```

Both modes require a fresh audit with the expected table sizes
and four independent integrals. Full replay also checks parameters
and sampling design exactly. It compares the three regenerated CSV
tables in `work/reproduction/objective_comparison/` with an absolute
tolerance of `1e-10` per numeric entry.

## Checking a failed rerun

Check the exit status before using an output. For a successful
run, `work/reproduction/receipt.json` must show `status` as `passed`
and `all_requested_checks_passed` as `true`. Inspect `checks` and
the requested options to see which files this run rebuilt. If a
program fails, open its `.stderr.txt` log in the same directory.

After parsing a valid command, the runner marks the receipt
incomplete before reading the manifest. It checks the list of
filenames against a fixed digest, checks sizes and SHA-256 hashes,
then runs the programs in a fresh copy. It rechecks the files and
manifest before moving results into place. A failure can leave old
and new files together. Only use results covered by a successful
run. These checks assume a trusted interpreter, runner and dependencies.
They cannot authenticate a replacement of both code and inputs.

```sh
python3 tests/test_receipt.py -v
```

The [receipt tests](tests/test_receipt.py) start with a previous
success in a temporary copy. They check for a nonzero exit and an
incomplete receipt after a changed input, empty or duplicated
manifest entries, a wrong version, disabled assertions or a program
failure. They also leave old files in place while a program exits
successfully without producing the new figures or numerical results.
The runner must reject the stale files.
