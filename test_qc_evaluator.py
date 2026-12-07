import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from qc_evaluator import evaluate_sample, load_samples


ROOT = Path(__file__).resolve().parent
HEADER = "sample_id,run_id,mean_target_depth_x,mapped_reads_pct,duplicate_reads_pct\n"
DEPTH = "mean_target_depth_x"
MAPPED = "mapped_reads_pct"
DUPLICATES = "duplicate_reads_pct"


class EvaluatorTests(unittest.TestCase):
    def load_text(self, content):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "samples.csv"
            path.write_text(content, encoding="utf-8")
            return load_samples(path)

    def test_benchmark_records_match_policy(self):
        expected = {
            "ONC001": ("PASS", (), ()),
            "ONC002": ("FAIL", (DEPTH,), ()),
            "ONC003": ("FAIL", (MAPPED,), ()),
            "ONC004": ("FAIL", (DUPLICATES,), ()),
            "ONC005": ("PASS", (), ()),
            "ONC006": ("INCOMPLETE", (), (DEPTH,)),
            "ONC007": ("INCOMPLETE", (), (MAPPED, DUPLICATES)),
            "ONC008": ("FAIL", (DEPTH, MAPPED, DUPLICATES), ()),
            "ONC009": ("FAIL", (DEPTH,), (MAPPED,)),
            "ONC010": ("PASS", (), ()),
        }
        results = [evaluate_sample(sample) for sample in load_samples(ROOT / "qc_samples.csv")]
        actual = {
            result.sample_id: (result.status, result.failing_fields, result.missing_fields)
            for result in results
        }
        self.assertEqual(actual, expected)

    def test_exact_precision_and_zero(self):
        samples = self.load_text(
            HEADER
            + "A,R,149.999999999999999999999999999,85,0\n"
            + "B,R,150,84.999999999999999999999999999,40\n"
            + "C,R,150,85,40.000000000000000000000000001\n"
        )
        results = [evaluate_sample(sample) for sample in samples]
        self.assertEqual([result.failing_fields for result in results], [(DEPTH,), (MAPPED,), (DUPLICATES,)])
        self.assertEqual(results[0].missing_fields, ())
        self.assertEqual(results[0].evidence[2].value, "0")

    def test_invalid_inputs(self):
        examples = (
            ("", ":1: expected columns"),
            (HEADER.replace(DUPLICATES, MAPPED), ":1: expected columns"),
            (HEADER, ":1: expected at least one sample"),
            (HEADER + "A,R,150,85\n", ":2: expected 5 cells"),
            (HEADER + "A,R,150,85,40,99\n", ":2: expected 5 cells"),
            (HEADER + "A,,150,85,40\n", ":2: sample_id and run_id"),
            (HEADER + "A,R,150,85,40\nA,S,150,85,40\n", ":3: duplicate sample_id"),
            (HEADER + "A,R,-1,85,40\n", ":2: mean_target_depth_x"),
            (HEADER + "A,R,150,101,40\n", ":2: mapped_reads_pct"),
            (HEADER + "A,R,150,85,101\n", ":2: duplicate_reads_pct"),
            (HEADER + "A,R,150,NaN,40\n", ":2: mapped_reads_pct"),
            (HEADER + "A,R,Infinity,85,40\n", ":2: mean_target_depth_x"),
            (HEADER + "A,R,oops,85,40\n", ":2: mean_target_depth_x"),
            (HEADER + 'A,R,"150,85,40\n', ":2: unexpected end of data"),
        )
        for content, message in examples:
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, message):
                self.load_text(content)

    def test_cli_evidence(self):
        run = subprocess.run(
            [sys.executable, str(ROOT / "qc_evaluator.py"), str(ROOT / "qc_samples.csv")],
            capture_output=True, text=True, check=True,
        )
        results = {result["sample_id"]: result for result in json.loads(run.stdout)}
        self.assertEqual(results["ONC009"]["run_id"], "RUN03")
        self.assertEqual(results["ONC009"]["evidence"][:2], [
            {"field": DEPTH, "value": "130", "operator": ">=", "threshold": "150"},
            {"field": MAPPED, "value": None, "operator": ">=", "threshold": "85"},
        ])

    def test_cli_rejects_invalid_later_row_without_partial_output(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "samples.csv"
            path.write_text(HEADER + "A,R,150,85,40\nB,R,150,101,40\n", encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(ROOT / "qc_evaluator.py"), str(path)],
                capture_output=True, text=True,
            )
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, "")
        self.assertIn("samples.csv:3: mapped_reads_pct", run.stderr)


if __name__ == "__main__":
    unittest.main()
