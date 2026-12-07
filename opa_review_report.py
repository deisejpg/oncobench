"""Render a human-readable OPA observation review from a local manifest."""

import argparse
import csv
from html import escape
from pathlib import Path

from opa_inputs import load_inputs
from opa_observations import COVERAGE_FIELDS, INFO_FIELDS
from opa_pilot import FIXTURE


def display(text):
    return escape(str(text)).replace("|", "&#124;").replace("`", "&#96;").replace("\n", " ").replace("\r", " ")


def render(inputs, *, fictional=False):
    lines = [
        "# OPA QC observation review",
        "",
        "Input: fictional OPA control exports." if fictional else "Input: local files from the supplied manifest.",
        "",
        "This report summarizes observed and missing measurements for review.",
        "Confirm the run and library association in the upstream export before using these measurements.",
        "",
        "| Run | Sample | DNA library | Sample name | Source fingerprints |",
        "| --- | --- | --- | --- | --- |",
    ]
    for entry in inputs.values():
        record = entry["record"]
        identity = "Matched Info.csv" if entry["sample_name_matched"] else "Unverified"
        integrity = "Matched manifest" if entry["fingerprints_matched"] else "Not supplied"
        ids = " | ".join(display(record[field]) for field in ("run_id", "sample_id", "library_id"))
        lines.append(f"| {ids} | {identity} | {integrity} |")

    tracked = {
        (scope, field): unit
        for scope, fields in (*INFO_FIELDS.items(), ("coverage", COVERAGE_FIELDS))
        for field, unit in fields.values()
    }
    for entry in inputs.values():
        record = entry["record"]
        rows = record["observations"]
        known = {(row["scope"], row["field"]) for row in rows}
        missing = [row for row in rows if row["value"] is None]
        absent = sorted(tracked.keys() - known)
        lines.extend(("", f"## {display(record['sample_id'])}", ""))
        if missing:
            fields = ", ".join(f"{item['scope']} {item['field'].replace('_', ' ')}" for item in missing)
            lines.append(f"**Reported as missing:** {fields}. Review the source rows below.")
        if absent:
            fields = ", ".join(f"{scope} {field.replace('_', ' ')}" for scope, field in absent)
            lines.append(f"**Not found in these inputs:** {fields}. Check the export and workflow applicability.")
        if not entry["fingerprints_matched"] or not entry["sample_name_matched"]:
            lines.append("**Identity or integrity review needed.** Confirm the pairing against the original export.")
        lines.extend(("", "| Scope | Measurement | Reported value | Source |", "| --- | --- | --- | --- |"))
        for row in rows:
            value = "Missing" if row["value"] is None else f"{display(row['value'])} {display(row['unit'])}"
            source = row["source"]
            lines.append(
                f"| {display(row['scope'])} | {display(row['field'].replace('_', ' '))} | {value} | "
                f"{display(source['file'])}, line {source['line']} |"
            )
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", nargs="?", type=Path, help="local manifest; default uses the fictional fixture")
    parser.add_argument("--require-fingerprints", action="store_true")
    args = parser.parse_args()
    try:
        inputs = load_inputs(
            args.manifest or FIXTURE / "manifest.json",
            require_fingerprints=args.require_fingerprints or args.manifest is None,
        )
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(render(inputs, fictional=args.manifest is None), end="")


if __name__ == "__main__":
    main()
