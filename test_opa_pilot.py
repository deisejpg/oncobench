import asyncio
import importlib.util
import unittest
from decimal import Decimal

from mcp_api import lookup
from opa_pilot import FIXTURE, PILOT, grade, prepare, records
from score_responses import read_object


class OpaPilotTests(unittest.TestCase):
    def test_key_evidence_matches_source_and_findings(self):
        key = read_object(PILOT / "expected_answers.json")
        observations = {
            (item["source"]["file"], item["source"]["line"]): item["value"]
            for record in records().values() for item in record["observations"]
        }
        for answer in key.values():
            for entry in answer["evidence"].values():
                source = (entry["file"], entry["line"])
                self.assertEqual(entry["value"], observations[source])
                self.assertTrue((FIXTURE / source[0]).is_file())
        mapd = key["O01"]["evidence"]
        self.assertEqual(key["O01"]["findings"], {
            library: "MISSING" if item["value"] is None else "REPORTED"
            for library, item in mapd.items()
        })
        coverage = key["O02"]["evidence"]
        self.assertEqual(key["O02"]["findings"]["higher_end_to_end"],
                         max(coverage, key=lambda library: Decimal(coverage[library]["value"])))
        reads = key["O03"]["evidence"]
        self.assertGreater(Decimal(reads["dna"]["value"]), Decimal(reads["rna"]["value"]))
        self.assertEqual(key["O03"]["findings"]["dna_vs_rna"], "HIGHER")

    def test_wrong_run_loses_evidence_credit_only(self):
        key = read_object(PILOT / "expected_answers.json")
        answer = key["O01"]
        wrong = {**answer, "evidence": {
            **answer["evidence"], "DEMO-DNA-02": {"file": "Info.csv", "line": 3, "value": "0"},
        }}
        report = grade(key, {"O01": wrong})
        self.assertEqual((report["correct_findings"], report["correct_evidence"]), (1, 0))
        self.assertEqual(grade(key, key)["exact_matches"], 3)

    def test_assisted_prompt_contains_no_observation_values(self):
        questions = read_object(PILOT / "questions.json")
        self.assertIn("49.999", prepare(questions, False)["O02"])
        self.assertNotIn("49.999", prepare(questions, True)["O02"])

    @unittest.skipUnless(importlib.util.find_spec("mcp"), "MCP SDK is not installed")
    def test_stdio_returns_the_same_record_as_inline(self):
        expected = records()
        for sample_id, record in expected.items():
            result = asyncio.run(lookup({"sample_id": sample_id}, name="get_opa_sample", opa_pilot=True))
            self.assertFalse(result.isError)
            self.assertEqual(result.structuredContent, record)
