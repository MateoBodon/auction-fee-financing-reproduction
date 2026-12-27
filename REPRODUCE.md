# Reproduction instructions

When Entry Fees Finance Auction Losses

Run every command below from the repository root with Python 3.12. The model
parameters are specified in the programs and the figure and data guides.
No external dataset is downloaded. Omit Python’s `-O` option. The checks
intentionally use assertions.

## Standard checks

```sh
python3 code/reproduce.py
```

The runner verifies the manifest, executes twelve programs, compares five
scientific result payloads exactly, and rechecks that the supplied files are
unchanged. It writes a receipt and program outputs under `work/reproduction/`.
A failure stops the run and identifies the output to inspect.

Use one run per checkout at a time. Check the exit status first.
For a valid invocation, the runner replaces the old receipt with
an incomplete one before it reads the manifest. A successful run ends
with `status` set to `passed` and `all_requested_checks_passed` set to
`true`. Inspect the checks listed there to see which options ran.
Running the separate chart preview leaves that receipt alone.

Each run uses a fresh copy of the verified inputs. The runner checks
new outputs there before moving them into the work directory. Files
from other runs can remain there. Use the receipt to tell what was
rebuilt. A failed run can leave a mixture of files, so only use
outputs from a successful run. Use a trusted Python interpreter and
the stated dependencies. Checks assume that the programs execute as
written.

The runner checks the file names against a fixed list digest, verifies
the size and SHA-256 of each input and compares the manifest bytes before
and after execution. This detects internal disagreement. It cannot
authenticate a substitute copy of both the runner and its inputs.

| Article result | Program in `code/` |
|---|---|
| Two-bidder financing switch and global branch comparison | `checks/n2_scalar.py`, `checks/n2_phase_brackets.py` |
| Continuous-cutoff bounds for the Figure 2 tables | `checks/n2_global.py` |
| Small-financing policy loss | `checks/small_share_series.py` |
| Full-support comparison | `checks/full_support_witness.py` |
| Three-bidder examples | `checks/n3_exact.py`, `checks/n3_independent.py` |
| Finite-bidder singleton guarantee | `checks/singleton_certificate.py` |
| Global screening monotonicity and closed forms | `checks/finite_n_screening.py`, `screening.py` |
| Size-law robustness and singleton-leakage boundary | `checks/size_law_robustness.py`, `checks/singleton_leakage_boundary.py` |
| Reported scalar values and plotted support events | `verify_values.py` |

The [Figure 2 certificate](N2_CERTIFICATE.md) gives the proof, tolerances,
rounding caveat and optional negative controls. Run the latter separately
with `python3 code/checks/test_n2_global.py -v`.

## Checking a failed rerun

Run `python3 tests/test_receipt.py -v` to exercise the command in
temporary copies. Each starts with a previous success. Changing an
input, emptying the manifest, duplicating a name, substituting a
different version, disabling assertions or failing the first program
must give a nonzero exit status and an incomplete receipt. Separate
tests simulate a successful exit with missing outputs. They leave
old files in place and check that the rerun fails anyway.

## Rebuild the README chart and explore the switch

```sh
python3 code/preview.py
```

The [preview program](code/preview.py) runs the cutoff certificate, joins
the full-financing fee samples up to the high switch limit, and draws the
lower plateau separately. It compares the rebuilt SVG byte for byte with
[the supplied chart](docs/fee-switch.svg). Open
`work/reproduction/financing.html` in a browser to compare singleton and
pair contributions for all six shares. Keep `fee-switch.svg` beside it.
The chart connects samples for illustration. The proof supplies the
bounds at the CSV inputs.

The preview uses only the standard library and works offline. It writes
under `work/reproduction/` and leaves the original figures untouched.

## Regenerate the original figures

Create an isolated environment and install the pinned dependencies:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python code/reproduce.py --plot-python .venv/bin/python
```

Installation may require network access; reproduction does not. The final
command also runs the standard checks. It regenerates three vector PDFs and
PNG previews in `work/reproduction/figure_rebuild/figures/`. The runner
checks their names and file headers, records the six hashes and compares all
six CSV/JSON coordinate files byte for byte with the supplied values.
Figure 1 uses `screening.py`; Figures 2 and 3 use `auction.py`.
`make_figures.py` draws all three. See [figures/README.md](figures/README.md)
for the correspondence between files, parameters and panels.

## Objective comparison

The supplied tables compare the printed and integrated objectives for a fixed
model design. To check the held tables and four independent inventory
integrals without repeating the entire grid:

```sh
.venv/bin/python code/reproduce.py --audit-numerical-python .venv/bin/python
```

The optional full replay evaluates the fixed 505-cell grid and the seeded
common-draw sampling exercise. It is substantially more costly and is not
needed to regenerate the figures or run the standard checks:

```sh
.venv/bin/python code/reproduce.py --numerical-python .venv/bin/python
```

The runner checks for a fresh audit of the four integrals and the expected
row counts in both numerical modes. The full replay compares parameters and sampling design exactly, then compares the
three generated CSV tables with an absolute tolerance of `1e-10` per numeric
entry. Read [data/README.md](data/README.md) for scope and file meanings. These
finite checks do not establish continuous-policy optima or empirical effects.
