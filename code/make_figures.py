"""Rebuild vector figures and their numerical data from analytic policies."""
from pathlib import Path
from dataclasses import asdict
from math import comb
import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from auction import (crossover2, fee2, fee3, h2, j2, policy2, success2,
                     peak_value2, bisect_increasing, singleton_certificate)
from screening import exponential_policy

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
COLORS = ["#334155", "#b45309", "#137b80", "#1d4e89"]
LINESTYLES = ["-", "--", "-.", ":"]


def write_rows(filename, rows):
    with (OUT/filename).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans", "font.size": 11,
                         "axes.titlesize": 11, "axes.labelsize": 11,
                         "legend.fontsize": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.linewidth": .7,
                         "xtick.labelsize": 10, "ytick.labelsize": 10,
                         "pdf.fonttype": 42, "ps.fonttype": 42})


def save(fig, name):
    fig.savefig(OUT/f"{name}.pdf", bbox_inches="tight",
                metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(OUT/f"{name}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def financing_figure():
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.4), constrained_layout=True)
    rows = []
    for color, linestyle, theta in zip(COLORS, LINESTYLES, [0, .25, .5, 1]):
        if theta == 0:
            leakages = [6*i/240 for i in range(241)]
            axes[0].plot(leakages, [fee2(policy2(x, theta), theta) for x in leakages],
                         color=color, ls=linestyle, label=r"$\theta=0$", lw=1.7)
        else:
            cross = crossover2(theta)
            leakages = [cross.leakage*i/180 for i in range(181)]
            thresholds = [bisect_increasing(lambda t: j2(t, theta), 0, cross.cutoff, x)
                          for x in leakages]
            axes[0].plot(leakages, [fee2(t, theta) for t in thresholds],
                         color=color, ls=linestyle, label=rf"$\theta={theta:g}$", lw=1.7)
            axes[0].plot([cross.leakage, 6], [cross.singleton_fee]*2,
                         color=color, ls=linestyle, lw=1.7)
            axes[0].scatter([cross.leakage]*2, [cross.high_fee, cross.singleton_fee],
                            color=color, s=20, zorder=4)
        for leakage in [6*i/240 for i in range(241)]:
            cutoff = policy2(leakage, theta)
            rows.append(dict(theta=theta, leakage=leakage, cutoff=cutoff,
                             fee=fee2(cutoff, theta),
                             success=success2(cutoff, leakage, theta)))
    axes[0].set(title="(a) Global optimal fee", xlabel=r"Leakage $L$", ylabel="Entry fee / initial resources",
                xlim=(0, 6), ylim=(0, 1.85))
    axes[0].legend(frameon=False, ncol=1, loc="upper left")

    theta = 1
    cross = crossover2(theta)
    leakages = [6*i/300 for i in range(301)]
    peaks = [bisect_increasing(lambda t: j2(t, 1), 0, .9, x) for x in leakages]
    peak_values = [peak_value2(t, 1) for t in peaks]
    singleton_policy_values = [success2(.5, x, 1) for x in leakages]
    axes[1].plot(leakages, peak_values, color=COLORS[3], lw=1.8, label="Pair-preserving policy")
    axes[1].plot(leakages, singleton_policy_values, color=COLORS[1], lw=1.8, ls="--",
                 label=r"Fixed cutoff $t=1/2$")
    axes[1].axvline(cross.leakage, color="#64748b", ls=":", lw=1)
    axes[1].scatter([cross.leakage], [.5], color="#111827", s=22, zorder=5)
    axes[1].annotate(r"$L_c\approx4.137$", (cross.leakage, .5),
                    xytext=(3.1, .65), fontsize=10,
                    arrowprops={"arrowstyle":"-", "color":"#64748b", "lw":.7})
    axes[1].set(title=r"(b) Policy values, $\theta=1$", xlabel=r"Leakage $L$",
                ylabel="Success probability", xlim=(0, 6), ylim=(.35, 1.03))
    axes[1].yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axes[1].legend(frameon=True, facecolor="white", edgecolor="none", framealpha=1,
                   loc="upper right")
    for ax in axes:
        ax.grid(axis="y", alpha=.17)
    save(fig, "financing_switch")
    write_rows("financing_policies.csv", rows)
    write_rows("financing_policy_values.csv", [dict(leakage=x, interior_cutoff=t,
               interior_success=v, fixed_cutoff_success=s)
               for x,t,v,s in zip(leakages, peaks, peak_values, singleton_policy_values)])
    crosses = [asdict(crossover2(theta)) for theta in [.01, .05, .1, .25, .5, 1]]
    write_rows("crossover_values.csv", crosses)


def count_figure():
    fig, ax = plt.subplots(figsize=(7.1, 3.8), constrained_layout=True)
    # Exact support inequalities establish all the success classifications;
    # no integration or low-leakage optimization is used in this figure.
    examples = [(2.8, .8), (2.8, 2/3), (10., .8), (10., 2/3)]
    labels = ["Higher-fee example\n" + r"$t=4/5$", "Singleton policy\n" + r"$t=2/3$"]*2
    positions = [0, 1, 2.6, 3.6]
    series = {"Successful singleton": [], "Successful pair": [],
              "Failed with entry": [], "No entry": []}
    rows = []
    for leakage, cutoff in examples:
        masses = [comb(3,k)*cutoff**(3-k)*(1-cutoff)**k for k in range(4)]
        singleton = masses[1]
        pair = masses[2] if leakage == 2.8 and cutoff == .8 else 0
        values = [singleton, pair, masses[2]+masses[3]-pair, masses[0]]
        for name, value in zip(series, values): series[name].append(value)
        rows.append(dict(leakage=leakage, cutoff=cutoff, fee=fee3(cutoff, 1),
                         success=singleton+pair, no_entry=masses[0],
                         successful_singleton=singleton, successful_pair=pair,
                         failed_with_entry=values[2]))
    bottom = [0.]*4
    for (name, values), color, hatch in zip(
            series.items(), ["#1d4e89", "#137b80", "#b45309", "#e5e7eb"],
            [None, "///", "...", None]):
        ax.bar(positions, values, bottom=bottom, label=name, width=.7, color=color,
               edgecolor="#475569", linewidth=.5, hatch=hatch)
        bottom = [a+b for a,b in zip(bottom, values)]
    for position, row in zip(positions, rows):
        ax.text(position, row["success"]+.022, f'{row["success"]:.1%} success',
                ha="center", va="bottom", fontsize=10,
                bbox={"facecolor":"white", "alpha":.9, "edgecolor":"none", "pad":1.5})
    ax.set_xticks(positions, labels)
    ax.set(ylim=(0, 1), ylabel="Outcome probability")
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.text(.5, 1.04, r"(a) Lower leakage: $\gamma=2.8$", transform=ax.get_xaxis_transform(),
            ha="center", fontsize=10)
    ax.text(3.1, 1.04, r"(b) Higher leakage: $\gamma=10$", transform=ax.get_xaxis_transform(),
            ha="center", fontsize=10)
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.21), ncol=2, frameon=False)
    save(fig, "entrant_count_comparison")
    write_rows("entrant_count_comparison.csv", rows)


def screening_figure():
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.4), constrained_layout=True)
    rows = []
    for count, color, linestyle in zip([2,3,5,10], COLORS, LINESTYLES):
        data = [exponential_policy(count, 4*i/200) for i in range(201)]
        rows += data
        for ax, field in zip(axes, ["q", "fee"]):
            ax.plot([r["gamma"] for r in data], [r[field] for r in data],
                    color=color, ls=linestyle, lw=1.7, label=rf"$N={count}$")
    axes[0].set(title="(a) Optimal nonentry probability", ylabel=r"Probability $q^*$", ylim=(0, 1))
    axes[1].set(title="(b) Implementing fee", ylabel="Entry fee / mean surplus", ylim=(0, None))
    for ax in axes:
        ax.set(xlabel=r"Leakage $\gamma$", xlim=(0,4))
        ax.grid(axis="y", alpha=.17)
        ax.legend(frameon=False, ncol=2)
    save(fig, "screening_exponential")
    write_rows("screening_exponential.csv", rows)


def main():
    OUT.mkdir(exist_ok=True)
    style()
    financing_figure()
    count_figure()
    screening_figure()
    (OUT/"scalar_values.json").write_text(json.dumps({
        "singleton_certificate_N3_full_funding": singleton_certificate(3, 1),
        "uniform_size_singleton_fee_N3_full_funding": fee3(2/3, 1),
        "interpretation": "Analytic-model illustrations; not empirical calibration or global grid search."},
        indent=2)+"\n")


if __name__ == "__main__":
    main()
