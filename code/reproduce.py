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
from tempfile import NamedTemporaryFile, TemporaryDirectory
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


# Hash the sorted names separately so a truncated list cannot verify itself.
# The manifest covers this file's contents, so hashing its own bytes here
# would introduce a cycle. This is a consistency check, not a signature.
EXPECTED_PATHS_SHA256 = "906fd23b3c08eba159dc80d4bcb6fe87e17ff6769be9e9d5b9d0563b591cc02e"


def verify_manifest(root=ROOT):
    raw = (root / "SCIENTIFIC_MANIFEST.json").read_bytes()
    manifest = json.loads(raw)
    if (manifest["schema_version"], manifest["title"], manifest["version"]) != (
        1, "auction-fee-financing-reproduction", "1.1.0-rc.2"
    ):
        raise ValueError("Unexpected manifest identity")
    names = sorted(row["path"] for row in manifest["files"])
    if any("\n" in name for name in names) or (
        hashlib.sha256("\n".join(names).encode()).hexdigest() != EXPECTED_PATHS_SHA256
    ):
        raise ValueError("Unexpected list of supplied files")
    for row in manifest["files"]:
        path = root / row["path"]
        if path.resolve() != path or not path.is_file() or (
            path.stat().st_size != row["bytes"] or digest(path) != row["sha256"]
        ):
            raise ValueError(f"Manifest mismatch for {row['path']}")
    return manifest, hashlib.sha256(raw).hexdigest()


def save_receipt(stage, receipt):
    """Replace the last complete JSON document in a single rename."""
    data = json.dumps(receipt, indent=2) + "\n"
    out = NamedTemporaryFile(mode="w", encoding="utf-8", dir=stage, delete=False)
    tmp = Path(out.name)
    try:
        with out:
            out.write(data)
        tmp.replace(stage / "receipt.json")
    finally:
        tmp.unlink(missing_ok=True)


def figure_hashes(folder, expected):
    """Only credit the PDFs and previews that this invocation generated."""
    outputs = {}
    for suffix, header in ((".pdf", b"%PDF-"), (".png", b"\x89PNG\r\n\x1a\n")):
        names = {path.name for path in folder.glob("*" + suffix)}
        if names != {stem + suffix for stem in expected}:
            raise ValueError(f"Unexpected set of {suffix} figures")
        for name in sorted(names):
            path = folder / name
            with path.open("rb") as stream:
                if stream.read(len(header)) != header:
                    raise ValueError(f"Invalid figure header: {name}")
            outputs[name] = digest(path)
    return outputs


def keep_outputs(fresh, stage):
    """Install generated files one by one. An interruption leaves no pass."""
    for source in sorted(fresh.rglob("*")):
        if source.is_symlink():
            raise ValueError("Unexpected output link")
        if source.is_file():
            target = stage / source.relative_to(fresh)
            if target.resolve() != target or target == stage / "receipt.json":
                raise ValueError(f"Unexpected output path: {target.name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            source.replace(target)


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
    # Invalidate any earlier success before reading even the first input.
    save_receipt(stage, {
        "status": "incomplete", "all_requested_checks_passed": False, "checks": [],
    })
    if not __debug__:
        raise SystemExit("Checks require assertions. Unset PYTHONOPTIMIZE and omit -O.")
    began = time.monotonic()
    manifest, initial_digest = verify_manifest()
    with TemporaryDirectory(dir=stage) as scratch:
        source = Path(scratch)
        for row in manifest["files"]:
            path = source / row["path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / row["path"], path)
        shutil.copyfile(ROOT / "SCIENTIFIC_MANIFEST.json", source / "SCIENTIFIC_MANIFEST.json")
        if verify_manifest(source)[1] != initial_digest:
            raise ValueError("The inputs changed while preparing the run")
        receipt = execute(args, source, stage, manifest, initial_digest)
        if verify_manifest(source)[1] != initial_digest or verify_manifest()[1] != initial_digest:
            raise ValueError("The inputs changed during the run")
        keep_outputs(source / "work/reproduction", stage)
    receipt["status"] = "passed"
    receipt["supplied_files_unchanged"] = True
    receipt["all_requested_checks_passed"] = True
    receipt["seconds"] = time.monotonic() - began
    save_receipt(stage, receipt)
    print(f"Completed in {receipt['seconds']:.1f}s; receipt: work/reproduction/receipt.json")


def execute(args, source, stage, manifest, initial_digest):
    fresh = source / "work/reproduction"
    receipt = {
        "python": sys.version, "platform": platform.platform(),
        "scope": "Analytical and numerical model verification; no empirical inference.",
        "supplied_file_count": len(manifest["files"]), "checks": [],
        "full_numerical_replay_requested": bool(args.numerical_python),
        "table_audit_requested": bool(args.numerical_python or args.audit_numerical_python),
        "plot_requested": bool(args.plot_python),
    }
    receipt.update(status="incomplete", all_requested_checks_passed=False,
                   manifest_sha256=initial_digest)
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["MPLCONFIGDIR"] = str(stage / "matplotlib")
    env.pop("PYTHONPATH", None)

    def run(name, command, cwd=source):
        start = time.monotonic()
        result = subprocess.run([str(value) for value in command], cwd=cwd,
                                env=env, capture_output=True, text=True)
        (stage / f"{name}.stdout.txt").write_text(result.stdout)
        (stage / f"{name}.stderr.txt").write_text(result.stderr)
        receipt["checks"].append({"name": name, "returncode": result.returncode,
                                  "seconds": time.monotonic() - start})
        if result.returncode:
            save_receipt(stage, receipt)
            raise RuntimeError(f"{name} failed; inspect work/reproduction/{name}.stderr.txt")
        print(f"Ran {name}", flush=True)

    for name, filename in STANDARD:
        run(name, [sys.executable, source / "code/checks" / filename])

    receipt["exact_payload_comparisons"] = []
    for filename in ["n2_scalar.json", "n3_exact.json", "finite_n_screening.json",
                     "size_law_robustness.json", "singleton_leakage_boundary.json"]:
        reference = json.loads((source / "data/reference" / filename).read_text())
        generated = json.loads((fresh / "checks" / filename).read_text())
        assert scientific_payload(reference) == scientific_payload(generated), filename
        receipt["exact_payload_comparisons"].append({"file": filename, "equal": True})

    audit_python = args.numerical_python or args.audit_numerical_python
    if audit_python:
        run("objective_table_audit", [audit_python.absolute(), source / "code/numerical/audit_objective_tables.py"])
        result = fresh / "objective_audit/objective_table_audit.json"
        if not result.is_file():
            raise ValueError("Missing fresh table audit")
        audit = json.loads(result.read_bytes())
        if (audit["status"] != "PASS"
                or audit["counts"] != {"grid": 505, "cutoffs": 101, "sampling": 9}
                or len(audit["independent_inventory_integrals"]) != 4):
            raise ValueError("Incomplete table audit")
        receipt["table_audit_sha256"] = digest(result)

    if args.numerical_python:
        run("source_grid_and_sampling", [args.numerical_python.absolute(), source / "code/numerical/compare_objectives.py"])
        original = source / "data/objective_comparison"
        generated = fresh / "objective_comparison"
        if not (generated / "results.json").is_file():
            raise ValueError("Missing fresh objective replay")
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

    if args.plot_python:
        plot_stage = fresh / "figure_rebuild"
        (plot_stage / "code").mkdir(parents=True, exist_ok=True)
        for filename in ["auction.py", "screening.py", "make_figures.py"]:
            shutil.copy2(source / "code" / filename, plot_stage / "code" / filename)
        run("figures", [args.plot_python.absolute(), plot_stage / "code/make_figures.py"], plot_stage)
        figure_source = plot_stage / "figures"
        stems = {"entrant_count_comparison", "financing_switch", "screening_exponential"}
        graphics = figure_hashes(figure_source, stems)
        identity = {}
        for filename in FIGURE_DATA:
            same = digest(source / "figures" / filename) == digest(figure_source / filename)
            assert same, f"Generated figure data differ: {filename}"
            identity[filename] = {"sha256": digest(figure_source / filename), "byte_identical": same}
        receipt["figure_data_identity"] = identity
        receipt["generated_figures"] = {
            name: value for name, value in graphics.items() if name.endswith(".pdf")
        }
        receipt["generated_previews"] = {
            name: value for name, value in graphics.items() if name.endswith(".png")
        }
        receipt["generated_figure_directory"] = "work/reproduction/figure_rebuild/figures"

    return receipt


if __name__ == "__main__":
    main()
