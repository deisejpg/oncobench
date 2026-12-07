import tempfile
import unittest
from pathlib import Path

from ion_amplicon_metrics import read_amplicon_metrics


class IonAmpliconTests(unittest.TestCase):
    def read(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ampliconmetrics.csv"
            path.write_text(text, encoding="utf-8")
            return read_amplicon_metrics(path)

    def test_reads_tsv_and_keeps_zero_total_unknown(self):
        rows = self.read("Region\tTotal\tTotalE2E\tChr\nA\t3\t2\t1\nB\t0\t0\t1\n")
        self.assertEqual(rows, [
            {"region": "A", "assigned_reads": 3, "end_to_end_reads": 2,
             "derived_end_to_end_pct": "66.666667", "source_line": 2},
            {"region": "B", "assigned_reads": 0, "end_to_end_reads": 0,
             "derived_end_to_end_pct": None, "source_line": 3},
        ])

    def test_rejects_malformed_inputs(self):
        header = "Region\tTotal\tTotalE2E\n"
        cases = (
            "Region,Total,TotalE2E\nA,1,1\n",
            header,
            header + "A\t1\n",
            header + "A\t1\t2\n",
            header + "A\t1\t\n",
            header + "A\t-1\t0\n",
            header + "A\t1\t1\nA\t1\t1\n",
        )
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.read(case)
