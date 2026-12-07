import csv
import unittest
from pathlib import Path

from qc_retrieval import SampleLookup


CSV = Path(__file__).resolve().with_name("qc_samples.csv")


class RetrievalTests(unittest.TestCase):
    def test_all_rows_match_csv_including_blanks(self):
        lookup = SampleLookup(CSV)
        with CSV.open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len(rows), 10)
        for row in rows:
            sample_id = row["sample_id"]
            with self.subTest(sample_id=sample_id):
                expected = {field: value or None for field, value in row.items()}
                self.assertEqual(lookup.get_sample(sample_id), expected)

    def test_unknown_id_is_rejected(self):
        lookup = SampleLookup(CSV)
        for sample_id in ("", "ONC999", "onc001", "ONC001 "):
            with self.subTest(sample_id=sample_id), self.assertRaisesRegex(ValueError, "unknown sample ID"):
                lookup.get_sample(sample_id)

    def test_returned_row_cannot_modify_source_snapshot(self):
        lookup = SampleLookup(CSV)
        row = lookup.get_sample("ONC009")
        row["mapped_reads_pct"] = "85"
        self.assertIsNone(lookup.get_sample("ONC009")["mapped_reads_pct"])

    def test_list_filters_exact_run_and_preserves_csv_order(self):
        lookup = SampleLookup(CSV)
        with CSV.open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        expected = [{field: value or None for field, value in row.items()} for row in rows]
        self.assertEqual(lookup.list_samples(), expected)
        self.assertEqual(lookup.list_samples("RUN02"), expected[4:8])
        self.assertEqual(lookup.list_samples("run02"), [])
