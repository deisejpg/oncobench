"""Verify the authored OPA fixture and its explicit file associations."""

import json
import unittest
from pathlib import Path

from opa_observations import read_coverage, read_info


class OpaFixtureIdentityTests(unittest.TestCase):
    def test_reused_barcode_keeps_records_separate(self):
        root = Path(__file__).resolve().parent / "benchmark/v0.3/fixtures/opa-synthetic"
        rows = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 2)
        self.assertEqual({row["barcode"] for row in rows}, {"DEMO-BC01"})
        identities = {
            (row["run_id"], row["sample_id"], row["library_id"]) for row in rows
        }
        self.assertEqual(len(identities), 2)

        actual = {}
        for row in rows:
            info = read_info(root / row["info"])
            coverage = read_coverage(root / row["coverage"])
            values = {(item["scope"], item["field"]): item["value"] for item in info + coverage}
            actual[row["run_id"]] = (
                values["dna", "mapd"],
                values["coverage", "end_to_end_reads"],
            )
        self.assertEqual(actual, {
            "DEMO-RUN-01": (None, "49.999"),
            "DEMO-RUN-02": ("0", "75"),
        })
