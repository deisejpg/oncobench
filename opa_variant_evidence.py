"""Summarize selected rows from existing OPA call tables."""

import argparse
import csv
import json
from pathlib import Path


PRESENT = {
    "snv": {"PRESENT (HETEROZYGOUS)", "PRESENT (HOMOZYGOUS)"},
    "cnv": {"PRESENT", "PRESENT (GAIN)", "PRESENT (LOSS)"},
    "fusion": {"PRESENT"},
}
FIELDS = {
    "snv": {
        "gene": ("Gene",),
        "amino_acid_change": ("AminoAcidChange", "AAChange"),
        "reported_allele_frequency": ("AlleleFrequency", "AlleleFraction"),
    },
    "cnv": {
        "variant_id": ("Variant ID",),
        "reported_cnv_ratio": ("CNV Ratio",),
    },
    "fusion": {
        "variant_id": ("Variant ID",),
        "variant_class": ("Oncomine Variant Class",),
        "read_counts": ("Read Counts",),
    },
}


def header_key(name):
    return "".join(name.split()).casefold()


def optional_value(raw):
    value = raw.strip()
    return None if value.upper() in {"", "NA", "N/A"} else value


def read_calls(path: Path, endpoint: str) -> dict:
    if endpoint not in PRESENT:
        raise ValueError(f"unknown endpoint: {endpoint!r}")
    calls = []
    unclassified_present = []
    rows_read = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t", strict=True)
        try:
            header = next((row for row in reader if any(cell.strip() for cell in row)), [])
            indexed = {header_key(name): index for index, name in enumerate(header)}
            if "" in indexed or len(indexed) != len(header):
                raise ValueError("empty or duplicate column name")
            columns = {}
            required = {"call": ("Call",), **FIELDS[endpoint]}
            for field, aliases in required.items():
                matches = [indexed[header_key(alias)] for alias in aliases if header_key(alias) in indexed]
                if len(matches) != 1:
                    raise ValueError(f"expected one column for {field} ({', '.join(aliases)})")
                columns[field] = matches[0]
            for row in reader:
                if not row or (len(row) == 1 and not row[0].strip()):
                    continue
                if len(row) != len(header):
                    raise ValueError("row width differs from the header")
                rows_read += 1
                call = optional_value(row[columns["call"]])
                source = {"file": path.name, "line": reader.line_num}
                if call is None:
                    raise ValueError("missing Call value")
                if call not in PRESENT[endpoint]:
                    continue
                evidence = {
                    field: optional_value(row[index]) for field, index in columns.items()
                }
                if endpoint == "fusion" and evidence["variant_class"] is None:
                    unclassified_present.append(source)
                    continue
                calls.append({**evidence, "source": source})
        except (ValueError, csv.Error) as error:
            raise ValueError(f"{path}:{reader.line_num}: {error}") from error
    return {
        "endpoint": endpoint,
        "source_file": path.name,
        "rows_read": rows_read,
        "selected_call_count": len(calls),
        "unclassified_present_rows": unclassified_present,
        "calls": calls,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("endpoint", choices=PRESENT)
    parser.add_argument("export", type=Path)
    args = parser.parse_args()
    try:
        result = read_calls(args.export, args.endpoint)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
