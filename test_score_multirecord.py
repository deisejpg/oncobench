import csv
import unittest
from collections import Counter

from qc_evaluator import COLUMNS, evaluate_sample, load_samples
from score_multirecord import DRAFT, ROOT, score
from score_responses import read_object


class MultiRecordTests(unittest.TestCase):
    def setUp(self):
        self.key = read_object(DRAFT / "expected_answers.json")

    def test_key_matches_source_and_policy(self):
        path = ROOT / "qc_samples.csv"
        with path.open(newline="", encoding="utf-8") as source:
            raw = {row["sample_id"]: row for row in csv.DictReader(source)}
        results = [evaluate_sample(sample) for sample in load_samples(path)]
        failed = [row for row in results if row.status == "FAIL"]
        passed = [row for row in results if row.status == "PASS"]
        missing = [row for row in results if "mapped_reads_pct" in row.missing_fields]
        multiple = [row for row in failed if len(row.failing_fields) > 1]
        self.assertNotIn("ONC999", raw)
        self.assertEqual(raw["ONC007"]["mapped_reads_pct"], "")
        groups = (
            (Counter(row.run_id for row in failed), failed, lambda row: row.failing_fields),
            ({row.sample_id: "PASS" for row in passed}, passed, lambda _: COLUMNS[2:]),
            ({row.sample_id: row.status for row in missing}, missing, lambda _: COLUMNS[2:]),
            ({"ONC007": "MISSING_METRIC", "ONC999": "UNKNOWN_SAMPLE"},
             [row for row in results if row.sample_id == "ONC007"], lambda _: ("mapped_reads_pct",)),
            ({row.sample_id: len(row.failing_fields) for row in multiple},
             multiple, lambda row: row.failing_fields),
        )
        for index, (findings, rows, fields) in enumerate(groups, 1):
            evidence = {
                row.sample_id: {field: raw[row.sample_id][field] or None for field in fields(row)}
                for row in rows
            }
            self.assertEqual(self.key[f"M{index:02}"], {"findings": findings, "evidence": evidence})

    def test_correct_and_mixed_submissions(self):
        self.assertEqual(score(self.key, self.key)["exact_matches"], 5)
        m04 = {"findings": self.key["M04"]["findings"], "evidence": {}}
        report = score(self.key, {"M02": self.key["M02"], "M04": m04})
        self.assertEqual((report["submitted_tasks"], report["exact_matches"]), (2, 1))
        self.assertEqual((report["correct_findings"], report["correct_evidence"]), (2, 1))

    def test_rejects_unknown_task_and_boolean_count(self):
        with self.assertRaisesRegex(ValueError, "unknown task"):
            score(self.key, {"M99": self.key["M01"]})
        with self.assertRaisesRegex(ValueError, "M01"):
            score(self.key, {"M01": {"findings": {"RUN02": True}, "evidence": {}}})
