# When Entry Fees Finance Auction Losses

A higher fee brings in more money per bidder to cover auction losses.
It also makes an empty auction more likely. In Mateo Bodon’s model,
the prospect of larger losses can eventually give the auctioneer
a reason to **cut the fee**.

Consider two potential bidders with independent uniform values and
a fixed auction size. An auction with one entrant always succeeds.
With two entrants, success depends on covering a loss that grows
with information leakage. When all fee revenue can cover losses,
the optimal fee rises with leakage to about **1.70 times initial
resources**, then falls to **0.50**.

![The optimal fee rises to 1.69949 as leakage approaches 4.13720. At the switch it ties with a fee of 0.5. Only the low fee remains optimal above it.](docs/fee-switch.svg)

## The cost of keeping the higher fee

At the switch near leakage 4.13720, both fees give a **50% chance
of success**. The table splits those successes by number of bidders
and reports each share as a percentage of all auctions.

| Fee | 1 bidder | 2 bidders |
|---|---:|---:|
| High | 41.48% | 8.52% |
| Low | 50.00% | 0.00% |

Hold the higher fee fixed. The chance of getting one entrant stays
the same, but successful pairs become rarer as leakage rises. They
disappear entirely near leakage **4.399**. By then the auctioneer gives
up 8.52 percentage points of success by keeping the higher fee.

[Change the financing share and move past the switch](https://mateobodon.com/work/auction-fees).
The [switch table](figures/crossover_values.csv) gives both fees for
six positive shares. When none of the fees can cover losses, the
optimal fee changes continuously.

<a name="how-close-is-the-reported-policy-to-the-best-possible-one"></a>

## The optimality argument

The [two-bidder proof](N2_CERTIFICATE.md) compares every possible
entry cutoff to show why no intermediate fee wins at the switch.
At each [stored input](figures/financing_policies.csv), the
[checker](code/checks/n2_global.py) shows that changing the cutoff
could improve success probability by less than 10⁻²⁴. That bound
uses success recomputed from the cutoff. Printed probabilities
have a separate rounding tolerance.

[Three article figures](figures/README.md) compare screening alone,
financing and a three-bidder example. A [separate calculation](data/README.md)
shows how conditioning on the number of entrants changes the preferred
fee in a ten-bidder model.

## Reproduce the comparison

Run both commands from the repository root with Python 3.12 and
assertions enabled. They use only the standard library.

```sh
python3 code/reproduce.py
python3 code/preview.py
```

In `work/reproduction/`, open `financing.html` with `fee-switch.svg`
beside it to compare the two sources of success at each financing share.
The [reproduction guide](REPRODUCE.md) covers the
[input manifest](SCIENTIFIC_MANIFEST.json), [boundary tests](code/checks/test_n2_global.py)
and figure rebuild.

<a name="can-an-old-success-survive-a-failed-rerun"></a>

Earlier outputs can survive a failed rerun.
[Check the latest receipt](REPRODUCE.md#checking-a-failed-rerun)
or [test how the runner handles stale files](tests/test_receipt.py).

## Cite and reuse

Cite Mateo Bodon’s article and the [software](CITATION.cff) separately.
This development build (`1.1.0-rc.2`) preserves the original solver,
tables and article figures. Codex added the alternative cutoff proof,
checker, tests, reader previews, reproduction updates and guide revisions
to the public 1.0.0 materials.

All values come from the model. The [MIT license](LICENSE) applies
to the [code and documentation](RIGHTS.md). The article is held separately.
