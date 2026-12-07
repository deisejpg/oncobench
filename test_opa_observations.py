import tempfile
import unittest
from pathlib import Path

from opa_observations import read_coverage, read_info


class OpaObservationTests(unittest.TestCase):
    def parse(self, reader, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic-report"
            path.write_text(text, encoding="utf-8")
            return reader(path)

    def test_info_separates_library_scope_and_keeps_missing_mapd(self):
        rows = self.parse(
            read_info,
            'Sample Name,"Fictional, Sample"\n\n'
            'MAPD,N/A\nMean Read Length (bp),51\n\n'
            'RNA Expression Ctrls Detected,0\nMean Read Length (bp),36\n'
            'Mapped Fusion Reads,20\n',
        )
        self.assertEqual(
            [(row["scope"], row["field"], row["value"]) for row in rows],
            [("dna", "mapd", None), ("dna", "mean_read_length", "51"),
             ("rna", "expression_controls_detected", "0"),
             ("rna", "mean_read_length", "36"), ("rna", "mapped_fusion_reads", "20")],
        )
        self.assertEqual(rows[0]["source"]["line"], 3)

    def test_coverage_evidence_keeps_zero_and_strips_percent_sign(self):
        rows = self.parse(read_coverage,
                          "Percent end-to-end reads: 49.999%\nTotal assigned amplicon reads: 0\n")
        self.assertEqual([row["value"] for row in rows], ["49.999", "0"])
        self.assertEqual([row["unit"] for row in rows], ["percent", "reads"])
        self.assertEqual(rows[1]["source"]["line"], 2)

    def test_bad_or_ambiguous_values_are_rejected(self):
        cases = [
            (read_info, "MAPD,0.2\nRNA Expression Ctrls Detected,0\n", "mixed DNA and RNA"),
            (read_info, "MAPD,0.2\n\nMAPD,0.3\n", "duplicate field"),
            (read_info, "MAPD\n", "metric value column"),
            (read_coverage, "Percent end-to-end reads: 101%\n", "out-of-range"),
            (read_coverage, "Total assigned amplicon reads: 0.5\n", "non-integer"),
            (read_coverage, "Unknown: 0\n", "no recognized"),
        ]
        for reader, contents, message in cases:
            with self.subTest(contents=contents), self.assertRaisesRegex(ValueError, message):
                self.parse(reader, contents)
