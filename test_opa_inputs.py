import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from opa_inputs import load_inputs
from opa_pilot import FIXTURE
from opa_review_report import render


class OpaInputTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "fixture"
        shutil.copytree(FIXTURE, self.root)
        self.manifest = self.root / "manifest.json"
        self.rows = json.loads(self.manifest.read_text())

    def save(self):
        self.manifest.write_text(json.dumps(self.rows), encoding="utf-8")

    def test_swapped_coverage_is_rejected_even_with_reused_barcode(self):
        self.rows[0]["coverage"], self.rows[1]["coverage"] = (
            self.rows[1]["coverage"], self.rows[0]["coverage"],
        )
        self.save()
        with self.assertRaisesRegex(ValueError, "fingerprint mismatch"):
            load_inputs(self.manifest, require_fingerprints=True)

    def test_mislabeled_info_rejected_even_with_matching_fingerprint(self):
        path = self.root / self.rows[0]["info"]
        path.write_text(path.read_text().replace("CONTROL-DEMO-01", "OTHER-SAMPLE"))
        self.rows[0]["info_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.save()
        with self.assertRaisesRegex(ValueError, "Sample Name disagrees"):
            load_inputs(self.manifest)

    def test_truncated_or_missing_source_is_detected(self):
        path = self.root / self.rows[0]["coverage"]
        path.write_text("Percent end-to-end reads: 49.999%\n")
        with self.assertRaisesRegex(ValueError, "fingerprint mismatch"):
            load_inputs(self.manifest)
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            load_inputs(self.manifest)

    def test_report_preserves_missing_zero_and_marks_unverified_pairing(self):
        for row in self.rows:
            del row["info_sha256"]
            del row["coverage_sha256"]
        self.save()
        with self.assertRaisesRegex(ValueError, "both source fingerprints"):
            load_inputs(self.manifest, require_fingerprints=True)
        report = render(load_inputs(self.manifest))
        self.assertIn("Matched Info.csv | Not supplied", report)
        self.assertIn("Identity or integrity review needed", report)
        self.assertIn("Missing | Info.csv, line 3", report)
        self.assertIn("0 ratio | run-02/Info.csv, line 3", report)


if __name__ == "__main__":
    unittest.main()
