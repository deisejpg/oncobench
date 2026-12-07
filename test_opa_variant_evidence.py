import tempfile
import unittest
from pathlib import Path

from opa_variant_evidence import read_calls


class OpaVariantEvidenceTests(unittest.TestCase):
    def parse(self, endpoint, content):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.tsv"
            path.write_text(content, encoding="utf-8")
            return read_calls(path, endpoint)

    def test_fusion_requires_present_and_preserves_unclassified_present_location(self):
        result = self.parse(
            "fusion", "Variant ID\tOncomine Variant Class\tRead Counts\tCall\n"
            "F1\tFusion\t12\tPRESENT\nF2\tFusion\t15\tABSENT\nF3\tN/A\t7\tPRESENT\n"
        )
        self.assertEqual(result["rows_read"], 3)
        self.assertEqual(result["selected_call_count"], 1)
        self.assertEqual(result["calls"][0]["variant_id"], "F1")
        self.assertEqual(result["unclassified_present_rows"][0]["line"], 4)

    def test_positive_cnv_retains_ratio_and_source(self):
        result = self.parse("cnv", "Variant ID\tCNV Ratio\tCall\nC1\t2.4\tPRESENT (GAIN)\n")
        self.assertEqual(result["selected_call_count"], 1)
        self.assertEqual(result["calls"][0]["reported_cnv_ratio"], "2.4")
        self.assertEqual(result["calls"][0]["source"]["line"], 2)

    def test_snv_aliases_are_independent_and_ambiguous_pairs_are_rejected(self):
        for aa, af in (("AAChange", "AlleleFrequency"), ("Amino Acid Change", "Allele Fraction")):
            with self.subTest(aa=aa, af=af):
                result = self.parse(
                    "snv", f"Gene\t{aa}\t{af}\tCall\nG1\tp.A1B\t0.20\tPRESENT (HETEROZYGOUS)\n"
                )
                self.assertEqual(result["calls"][0]["amino_acid_change"], "p.A1B")
                self.assertEqual(result["calls"][0]["reported_allele_frequency"], "0.20")
        with self.assertRaisesRegex(ValueError, "expected one column"):
            self.parse("snv", "Gene\tAAChange\tAlleleFrequency\tAlleleFraction\tCall\n")

    def test_empty_selection_differs_from_missing_or_malformed_file(self):
        header = "Variant ID\tCNV Ratio\tCall\n"
        for text in (header, header + "C1\t0\tABSENT\n"):
            self.assertEqual(self.parse("cnv", text)["selected_call_count"], 0)
        with self.assertRaisesRegex(ValueError, "missing Call"):
            self.parse("cnv", header + "C1\t0\t\n")
        with self.assertRaisesRegex(ValueError, "row width"):
            self.parse("cnv", header + "C1\t0\n")
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(FileNotFoundError):
            read_calls(Path(directory) / "unavailable.tsv", "cnv")
