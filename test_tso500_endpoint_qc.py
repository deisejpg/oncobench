import json
import unittest
from pathlib import Path

from tso500_endpoint_qc import evaluate, evaluate_document


class Tso500EndpointTests(unittest.TestCase):
    def test_small_variant_preserves_missing_and_does_not_round(self):
        path = Path(__file__).resolve().parent / "benchmark/v0.3/tso500-small-variant.synthetic.json"
        checks = evaluate_document("small_variant", json.loads(path.read_text(encoding="utf-8")))
        self.assertEqual([check["status"] for check in checks], ["PASS", "FAIL", "MISSING"])

    def test_cnv_uses_its_own_fields_and_inclusive_boundaries(self):
        checks = evaluate("cnv", {
            "COVERAGE_MAD": "0.210", "MEDIAN_BIN_COUNT_CNV_TARGET": "1.0",
        })
        self.assertEqual([check["status"] for check in checks], ["PASS", "PASS"])
        self.assertEqual(evaluate("cnv", {"COVERAGE_MAD": "0.21001"})[0]["status"], "FAIL")

    def test_same_name_has_a_different_limit_in_rna(self):
        self.assertEqual(evaluate("small_variant", {"MEDIAN_INSERT_SIZE": "75"})[2]["status"], "PASS")
        self.assertEqual(evaluate("rna_fusion", {"MEDIAN_INSERT_SIZE": "75"})[1]["status"], "FAIL")

    def test_invalid_observation_cannot_pass(self):
        for invalid in ("NaN", "Infinity", "-1", "101", "", 90):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                evaluate("small_variant", {"PCT_EXON_50X": invalid})

    def test_document_rejects_wrong_workflow_or_library(self):
        doc = {"workflow": "TSO500 Local App 2.0", "library": "DNA", "metrics": {}}
        with self.assertRaisesRegex(ValueError, "expected a RNA library"):
            evaluate_document("rna_fusion", doc)
        doc["workflow"] = "DRAGEN TSO500 2.5"
        with self.assertRaisesRegex(ValueError, "expected workflow"):
            evaluate_document("small_variant", doc)
