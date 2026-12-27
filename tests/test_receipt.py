"""Exercise a failed rerun in a temporary copy. OpenAI Codex."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.path = self.root / "SCIENTIFIC_MANIFEST.json"
        self.manifest = json.loads((ROOT / self.path.name).read_bytes())
        for row in self.manifest["files"]:
            relative = Path(row["path"])
            if relative.is_absolute() or ".." in relative.parts:
                self.fail("Invalid fixture path")
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / row["path"], path)
        self.receipt = self.root / "work/reproduction/receipt.json"
        self.receipt.parent.mkdir(parents=True)
        self.receipt.write_text('{"all_requested_checks_passed":true}\n')

    def rejects(self, message, *flags, args=()):
        self.path.write_text(json.dumps(self.manifest))
        result = subprocess.run(
            [sys.executable, "-I", "-B", *flags, "code/reproduce.py", *args],
            cwd=self.root, capture_output=True, text=True, timeout=60,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)
        report = json.loads(self.receipt.read_bytes())
        self.assertIs(report["all_requested_checks_passed"], False)
        self.assertEqual(report["status"], "incomplete")
        return report

    def test_changed_input(self):
        (self.root / "README.md").write_text("changed")
        self.rejects("Manifest mismatch")

    def test_empty_manifest(self):
        self.manifest["files"].clear()
        self.rejects("Unexpected list")

    def test_duplicate_replacing_a_name(self):
        files = self.manifest["files"]
        files[1] = files[0]
        self.rejects("Unexpected list")

    def test_wrong_version(self):
        self.manifest["version"] = "other"
        self.rejects("Unexpected manifest identity")

    def test_optimized(self):
        self.rejects("Checks require assertions", "-O")

    def substitute(self, program, body):
        """A temporary program with a consistent manifest and known behavior."""
        (self.root / program).write_bytes(body)
        row = next(r for r in self.manifest["files"] if r["path"] == program)
        row.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())

    def test_failing_program(self):
        self.substitute("code/checks/n2_scalar.py", b"raise SystemExit(7)\n")
        report = self.rejects("failed")
        self.assertEqual(report["checks"][-1]["returncode"], 7)

    def test_stale_figures(self):
        old = self.receipt.parent / "figure_rebuild/figures"
        shutil.copytree(self.root / "figures", old)
        (old / "unrelated.pdf").write_bytes(b"%PDF-")
        self.substitute("code/make_figures.py", b"pass\n")
        self.rejects("Unexpected set of .pdf", args=("--plot-python", sys.executable))
        self.assertTrue((old / "unrelated.pdf").exists())

    def test_missing_preview(self):
        self.substitute("code/make_figures.py", (
            "from pathlib import Path\n"
            "import shutil\n"
            "folder = Path(__file__).resolve().parents[1] / 'figures'\n"
            "shutil.copytree(folder.parents[3] / 'figures', folder)\n"
            "(folder / 'entrant_count_comparison.png').unlink(missing_ok=True)\n"
        ).encode())
        self.rejects("Unexpected set of .png", args=("--plot-python", sys.executable))

    def test_stale_audit(self):
        old = self.receipt.parent / "objective_audit"
        old.mkdir()
        (old / "objective_table_audit.json").write_bytes(b'{"status":"PASS"}')
        self.substitute("code/numerical/audit_objective_tables.py", b"pass\n")
        self.rejects("Missing fresh table audit", args=("--audit-numerical-python", sys.executable))

    def test_stale_tables(self):
        old = self.receipt.parent / "objective_comparison"
        shutil.copytree(self.root / "data/objective_comparison", old)
        self.substitute("code/numerical/compare_objectives.py", b"pass\n")
        # This fixture passes the audit gate without installing the numerical stack.
        self.substitute("code/numerical/audit_objective_tables.py", (
            "from pathlib import Path\n"
            "import json\n"
            "out = Path(__file__).resolve().parents[2] / 'work/reproduction/objective_audit'\n"
            "out.mkdir(parents=True)\n"
            "report = dict(status='PASS', counts=dict(grid=505, cutoffs=101, sampling=9),\n"
            "              independent_inventory_integrals=[{}]*4)\n"
            "(out / 'objective_table_audit.json').write_text(json.dumps(report))\n"
        ).encode())
        self.rejects("Missing fresh objective replay", args=("--numerical-python", sys.executable))


if __name__ == "__main__":
    unittest.main()
