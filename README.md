# When Entry Fees Finance Auction Losses

**Why would an auctioneer cut the entry fee as information leakage rises?**
A high fee helps cover losses when two bidders enter. But it also keeps
bidders out. Once too few two-bidder auctions can succeed, a lower fee
wins by making exactly one entrant more likely.

![At full financing the optimal fee rises to 1.69949, then falls to 0.5 at leakage about 4.13720. Both fees give 50% success at the exact switch.](docs/fee-switch.svg)

At the exact switch, the two fees achieve the same **50% success rate**
in different ways. With the higher fee, about 41.48% of all auctions
succeed with one entrant and 8.52% succeed with two. With the lower fee,
all successes come from one entrant. Keep the high cutoff until leakage
reaches 6 and those pair successes disappear, costing **8.52 percentage
points** relative to the optimum.

This example assumes two independent uniform bidders, deterministic size
and full use of fees to finance losses. The [switch table](figures/crossover_values.csv)
covers six financing shares. With zero financing the fee changes continuously.

## Reproduce the comparison

Run from the repository root with Python 3.12 and assertions enabled.
Both commands use only the standard library.

```sh
python3 code/reproduce.py
python3 code/preview.py
```

The first command runs 12 programs, compares five scientific results
exactly with their references and checks the [manifest](SCIENTIFIC_MANIFEST.json)
before and after execution. The second rebuilds this chart, checks it byte for
byte and writes `work/reproduction/financing.html`. Open that file locally
to compare the mix of successes across financing shares.

## How close is the reported policy to the best possible one?

The [supplemental argument](N2_CERTIFICATE.md) bounds success across
**all cutoffs** at each of the [964 stored inputs](figures/financing_policies.csv).
At those decimal inputs, switching from the stored cutoff can improve
success by less than $10^{-24}$. The bound applies to success recomputed
from each cutoff. It does not measure the accuracy of printed probabilities
or of separate points used to draw the original figure.

OpenAI Codex wrote the [checker](code/checks/n2_global.py), its
[tests](code/checks/test_n2_global.py), the supplemental argument,
reader previews and integration edits from the public 1.0.0 materials.
The original solver, tables and article figures are unchanged.

- [Reproduction guide](REPRODUCE.md) · tests, figure regeneration and optional numerical replay
- [Original figures](figures/README.md) · screening, financing and the three-bidder examples
- [Numerical comparisons](data/README.md) · model assumptions and sampling design

## Can an old success survive a failed rerun?

An earlier runner could leave a successful receipt in place when a
later run failed its first input check. The revised runner marks that
receipt incomplete first. Only a completed run can replace it with a
pass. Each run starts in a fresh directory. Even when a plotting program
exits successfully, the runner rejects a missing chart. The
[regression tests](tests/test_receipt.py) include a rerun with old
figures still on disk.

OpenAI Codex wrote these checks and the revised runner logic. The
[reproduction guide](REPRODUCE.md#checking-a-failed-rerun) gives the
command and explains the limits of the receipt.

## Cite and reuse

Version `1.1.0-rc.2` identifies this development copy of the software.
It does not identify an article version or indicate a hosted release.
The article is held separately. These calculations use no empirical data.
See [citation and authorship](CITATION.cff) and the [scope](RIGHTS.md)
of the [MIT license](LICENSE).
