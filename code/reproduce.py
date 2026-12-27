"""Check the supplied calculations and optionally regenerate the figures.

The supplied scientific files remain unchanged. Generated files and logs are
written under work/reproduction/.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
STANDARD = [
    ("n2_scalar", "n2_scalar.py"),
    ("n2_global_brackets", "n2_phase_brackets.py"),
    ("n2_global_certificate", "n2_global.py"),
    ("small_share_series", "small_share_series.py"),
    ("full_support_witness", "full_support_witness.py"),
    ("original_n3", "n3_exact.py"),
    ("independent_n3", "n3_independent.py"),
    ("singleton_certificate", "singleton_certificate.py"),
    ("finite_n_screening", "finite_n_screening.py"),
    ("size_law_robustness", "size_law_robustness.py"),
    ("singleton_leakage_boundary", "singleton_leakage_boundary.py"),
    ("reported_values", "../verify_values.py"),
]
FIGURE_DATA = [
    "crossover_values.csv", "financing_policies.csv",
    "financing_policy_values.csv", "entrant_count_comparison.csv",
    "screening_exponential.csv", "scalar_values.json",
]
PROVENANCE_KEYS = {"code_sha256", "source_sha256", "sha256"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scientific_payload(record):
    return {key: value for key, value in record.items() if key not in PROVENANCE_KEYS}


def verify_manifest():
    manifest = json.loads((ROOT / "SCIENTIFIC_MANIFEST.json").read_text())
    for record in manifest["files"]:
        path = ROOT / record["path"]
        if not path.is_file() or path.stat().st_size != record["bytes"] or digest(path) != record["sha256"]:
            raise ValueError(f"A supplied scientific file differs from its manifest: {record['path']}")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--numerical-python", type=Path,
                        help="Interpreter for the optional fixed 505-cell comparison and sampling replay.")
    parser.add_argument("--audit-numerical-python", type=Path,
                        help="Interpreter for held-table checks and four independent integrals, without the full replay.")
    parser.add_argument("--plot-python", type=Path,
                        help="Interpreter with Matplotlib for figure regeneration.")
    args = parser.parse_args()
    stage = ROOT / "work/reproduction"
    stage.mkdir(parents=True, exist_ok=True)
    began = time.monotonic()
    manifest = verify_manifest()
    receipt = {
        "python": sys.version, "platform": platform.platform(),
        "scope": "Analytical and numerical model verification; no empirical inference.",
        "supplied_file_count": len(manifest["files"]), "checks": [],
        "full_numerical_replay_requested": bool(args.numerical_python),
        "plot_requested": bool(args.plot_python),
    }
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["MPLCONFIGDIR"] = str(stage / "matplotlib")
    env.pop("PYTHONPATH", None)

    def save_receipt():
        (stage / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")

    def run(name, command, cwd=ROOT):
        start = time.monotonic()
        result = subprocess.run([str(value) for value in command], cwd=cwd,
                                env=env, capture_output=True, text=True)
        (stage / f"{name}.stdout.txt").write_text(result.stdout)
        (stage / f"{name}.stderr.txt").write_text(result.stderr)
        receipt["checks"].append({"name": name, "returncode": result.returncode,
                                  "seconds": time.monotonic() - start})
        if result.returncode:
            save_receipt()
            raise RuntimeError(f"{name} failed; inspect work/reproduction/{name}.stderr.txt")
        print(f"PASS {name}", flush=True)

    for name, filename in STANDARD:
        run(name, [sys.executable, ROOT / "code/checks" / filename])

    receipt["exact_payload_comparisons"] = []
    for filename in ["n2_scalar.json", "n3_exact.json", "finite_n_screening.json",
                     "size_law_robustness.json", "singleton_leakage_boundary.json"]:
        reference = json.loads((ROOT / "data/reference" / filename).read_text())
        generated = json.loads((stage / "checks" / filename).read_text())
        assert scientific_payload(reference) == scientific_payload(generated), filename
        receipt["exact_payload_comparisons"].append({"file": filename, "equal": True})

    audit_python = args.numerical_python or args.audit_numerical_python
    if audit_python:
        run("objective_table_audit", [audit_python.absolute(), ROOT / "code/numerical/audit_objective_tables.py"])

    if args.numerical_python:
        run("source_grid_and_sampling", [args.numerical_python.absolute(), ROOT / "code/numerical/compare_objectives.py"])
        original = ROOT / "data/objective_comparison"
        generated = stage / "objective_comparison"
        before = json.loads((original / "results.json").read_text())
        after = json.loads((generated / "results.json").read_text())
        assert before["parameters"] == after["parameters"]
        assert before["sampling"] == after["sampling"]
        differences = {}
        for filename in ["grid.csv", "cutoffs.csv", "sampling.csv"]:
            with (original / filename).open() as stream:
                old = list(csv.DictReader(stream))
            with (generated / filename).open() as stream:
                new = list(csv.DictReader(stream))
            assert len(old) == len(new), filename
            largest = 0.0
            for oldrow, newrow in zip(old, new):
                assert oldrow.keys() == newrow.keys()
                for key in oldrow:
                    a, b = oldrow[key], newrow[key]
                    if a == b:
                        continue
                    try:
                        difference = abs(float(a) - float(b))
                    except ValueError:
                        raise AssertionError((filename, key, a, b))
                    largest = max(largest, difference)
                    assert difference <= 1e-10, (filename, key, a, b)
            differences[filename] = {"rows": len(new), "max_absolute_difference": largest,
                                     "byte_identical": digest(original / filename) == digest(generated / filename)}
        receipt["source_grid_reproduction"] = differences

    figure_source = ROOT / "figures"
    if args.plot_python:
        plot_stage = stage / "figure_rebuild"
        (plot_stage / "code").mkdir(parents=True, exist_ok=True)
        for filename in ["auction.py", "screening.py", "make_figures.py"]:
            shutil.copy2(ROOT / "code" / filename, plot_stage / "code" / filename)
        run("figures", [args.plot_python.absolute(), plot_stage / "code/make_figures.py"], plot_stage)
        figure_source = plot_stage / "figures"
        identity = {}
        for filename in FIGURE_DATA:
            same = digest(ROOT / "figures" / filename) == digest(figure_source / filename)
            assert same, f"Generated figure data differ: {filename}"
            identity[filename] = {"sha256": digest(figure_source / filename), "byte_identical": same}
        receipt["figure_data_identity"] = identity
        receipt["generated_figures"] = {
            path.name: digest(path) for path in sorted(figure_source.glob("*.pdf"))
        }
        receipt["generated_figure_directory"] = "work/reproduction/figure_rebuild/figures"

    verify_manifest()
    receipt["supplied_files_unchanged"] = True
    receipt["all_requested_checks_passed"] = True
    receipt["seconds"] = time.monotonic() - began
    save_receipt()
    print(f"Completed in {receipt['seconds']:.1f}s; receipt: work/reproduction/receipt.json")


if __name__ == "__main__":
    main()
