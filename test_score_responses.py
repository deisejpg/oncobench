import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import score_responses as scorer


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.key = scorer.load_answer_key()

    def test_complete_correct_submission(self):
        report = scorer.score(self.key, self.key)
        self.assertEqual(report["submitted_tasks"], 10)
        self.assertEqual(report["exact_matches"], 10)
        self.assertEqual(report["correct_by_check"], dict.fromkeys(scorer.CHECKS, 10))

    def test_mixed_example(self):
        path = scorer.ROOT / "benchmark" / "example_responses.json"
        report = scorer.score(self.key, scorer.read_object(path))
        self.assertEqual((report["total_tasks"], report["submitted_tasks"], report["exact_matches"]), (10, 9, 8))
        self.assertEqual(report["correct_by_check"], {
            "sample_id": 9, "run_id": 9, "status": 9,
            "failing_fields": 9, "missing_fields": 8, "evidence": 8,
        })
        self.assertFalse(report["tasks"]["Q09"]["checks"]["missing_fields"])
        self.assertFalse(report["tasks"]["Q09"]["checks"]["evidence"])
        self.assertFalse(report["tasks"]["Q10"]["submitted"])

    def test_array_order_and_exact_decimal_equivalence(self):
        answer = copy.deepcopy(self.key["Q08"])
        answer["failing_fields"].reverse()
        answer["evidence"].reverse()
        answer["evidence"][0]["value"] = "45.000"
        self.assertEqual(scorer.score(self.key, {"Q08": answer})["exact_matches"], 1)
        answer["evidence"][0]["value"] = "45.000000000000000000000000001"
        self.assertFalse(scorer.score(self.key, {"Q08": answer})["tasks"]["Q08"]["checks"]["evidence"])
        answer["evidence"].pop()
        self.assertFalse(scorer.score(self.key, {"Q08": answer})["tasks"]["Q08"]["checks"]["evidence"])

    def test_rejects_unknown_task_duplicate_evidence_and_bad_decimal(self):
        with self.assertRaisesRegex(ValueError, "unknown task IDs"):
            scorer.score(self.key, {"Q11": self.key["Q01"]})
        answer = copy.deepcopy(self.key["Q01"])
        answer["evidence"].append(answer["evidence"][0])
        with self.assertRaisesRegex(ValueError, "Q01: duplicate evidence"):
            scorer.score(self.key, {"Q01": answer})
        answer["evidence"].pop()
        answer["evidence"][0]["value"] = "NaN"
        with self.assertRaisesRegex(ValueError, "finite decimal string"):
            scorer.score(self.key, {"Q01": answer})

    def test_cli_rejects_duplicate_keys_without_partial_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "responses.json"
            path.write_text('{"Q01": {}, "Q01": {}}', encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(scorer.ROOT / "score_responses.py"), str(path)],
                text=True, capture_output=True,
            )
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, "")
        self.assertIn("duplicate JSON key 'Q01'", run.stderr)

    def test_detects_answer_key_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(scorer.ROOT / "benchmark", root / "benchmark")
            shutil.copyfile(scorer.ROOT / "qc_samples.csv", root / "qc_samples.csv")
            self.key["Q05"]["status"] = "FAIL"
            (root / "benchmark" / "expected_answers.json").write_text(
                json.dumps(self.key), encoding="utf-8",
            )
            with patch.object(scorer, "ROOT", root):
                with self.assertRaisesRegex(ValueError, "Q05: expected answer disagrees"):
                    scorer.load_answer_key()


if __name__ == "__main__":
    unittest.main()
