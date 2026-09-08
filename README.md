# Reproduction materials

When Entry Fees Finance Auction Losses

Mateo Bodon  
Yale University, New Haven, Connecticut, USA  
Corresponding author: mateo.bodon@yale.edu  
ORCID: 0009-0004-5012-835X

Greater information leakage can make a lower auction entry fee optimal when fee revenue finances losses. The paper explains the switch from preserving auctions with two entrants to encouraging successful singletons, establishes the screening benchmark, and measures the success lost by retaining or transferring a policy.

This repository contains the calculation and figure code, generated model
values and reproduction instructions for the article. No empirical dataset,
credentials or proprietary software is needed. The proofs and full model
arguments are in the separately held article.

## Reproduce the calculations

Use Python 3.12. From the repository root, run:

```sh
python3 code/reproduce.py
```

The standard checks use only the Python standard library. The run executes eleven supporting programs and compares five
generated result payloads exactly with the supplied references. The analytical
proofs establish global claims; the checks verify arithmetic and implementation.

To regenerate all three figures and verify their coordinates, create the pinned
Python environment described in [REPRODUCE.md](REPRODUCE.md). Standard and figure
runs write new outputs under `work/reproduction/` and preserve the supplied files.

## Find the results

`code/` contains the calculations and figure programs. `figures/` contains the
vector figures and their coordinates; its [guide](figures/README.md) explains
units, parameters and interpretation. `data/` contains supporting
numerical comparisons and reference values. Its [guide](data/README.md) maps
those files to the checks and describes the fixed comparison design.

[REPRODUCE.md](REPRODUCE.md) maps the programs to results and gives the complete
commands. `SCIENTIFIC_MANIFEST.json` records the size and SHA-256 identity of
every distributed file except itself. The runner verifies it before and after
execution.

## Citation and reuse

[CITATION.cff](CITATION.cff) identifies the article and author. Cite the article
title and the version of the reproduction materials used. The original code
and accompanying documentation use the [MIT License](LICENSE); see
[RIGHTS.md](RIGHTS.md) for its scope.
