# When Entry Fees Finance Auction Losses

**Why would an auctioneer cut the entry fee as information leakage rises?**

In this example from Mateo Bodon’s model, an auction with one entrant
always succeeds. With two entrants, success depends on covering a loss
that grows with leakage. A higher fee helps cover the loss but
discourages entry.

The bidders have independent uniform values, auction size is fixed
and all fee revenue can cover losses. As leakage crosses a threshold
near **4.13720**, the optimal fee falls from about **1.69949 to 0.5**
times the initial resources.

![At full financing the optimal fee rises to 1.69949, then falls to 0.5 at leakage about 4.13720. Both fees give 50% success at the exact switch.](docs/fee-switch.svg)

At the exact switch, both fees give a **50% chance of success**.

- With the higher fee, about 41.48% of all auctions succeed with one
  entrant and 8.52% succeed with two.
- With the lower fee, all successes come from one entrant.

Why does the lower fee win after the switch? At the higher fee, the
chance of a single entrant stays near 41.48% as leakage rises, but
fewer auctions with two entrants succeed. By the time leakage reaches
6, none do. Keeping that fee then costs **8.52 percentage points**
of success relative to the lower fee.

[Change the financing share](https://mateobodon.com/work/auction-fees)
or read the [switch table](figures/crossover_values.csv) for six positive
shares. With zero financing the fee changes continuously.

## Reproduce the comparison

Run from the repository root with Python 3.12 and assertions enabled.
Both commands use only the standard library.

```sh
python3 code/reproduce.py
python3 code/preview.py
```

The first command checks the [manifest](SCIENTIFIC_MANIFEST.json)
before and after running 12 programs. It compares five results exactly
with their references. The second command rebuilds the chart and
checks it byte for byte. Open `work/reproduction/financing.html`
locally with `fee-switch.svg` beside it to compare the two routes to
success across financing shares.

## How close is the reported policy to the best possible one?

The [supplemental argument](N2_CERTIFICATE.md) bounds success across
**all cutoffs** at each of the [964 stored inputs](figures/financing_policies.csv).
At those decimal inputs, switching from the stored cutoff can improve
success by less than 10⁻²⁴. The bound applies to success recomputed
from each cutoff. It does not measure the accuracy of printed probabilities
or of separate points used to draw the original figure.

- [Reproduction guide](REPRODUCE.md) · tests, figure regeneration and optional numerical replay
- [Original figures](figures/README.md) · screening, financing and the three-bidder examples
- [Numerical comparisons](data/README.md) · model assumptions and sampling design

## Can an old success survive a failed rerun?

A previous run’s files can remain on disk. Check the exit status and
`work/reproduction/receipt.json`. The runner marks the receipt incomplete
before it checks inputs. The [rerun guide](REPRODUCE.md#checking-a-failed-rerun)
explains how the [tests](tests/test_receipt.py) catch stale results.

Codex added the cutoff argument, [checker](code/checks/n2_global.py),
[tests](code/checks/test_n2_global.py), reader previews, rerun checks
and runner updates to the public 1.0.0 materials. The original solver,
tables and article figures are unchanged.

## Cite and reuse

The software is a development build (`1.1.0-rc.2`). The article is held
separately. These calculations use no empirical data.
See [citation and authorship](CITATION.cff) and the [scope](RIGHTS.md)
of the [MIT license](LICENSE).
