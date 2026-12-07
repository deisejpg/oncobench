"""Load paired OPA observations with explicit identity and file-integrity checks."""

import hashlib
import json
import re
from pathlib import Path

from opa_observations import read_coverage, read_info_document
from score_responses import unique_object


ID_FIELDS = ("run_id", "sample_id", "library_id", "barcode")
FILE_FIELDS = ("info", "coverage")
HASH_FIELDS = ("info_sha256", "coverage_sha256")


def load_inputs(manifest_path: Path, *, require_fingerprints=False):
    root = manifest_path.parent.resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if not isinstance(manifest, list) or not manifest:
        raise ValueError("expected a nonempty manifest array")
    result = {}
    used_files = set()
    for row in manifest:
        if not isinstance(row, dict) or any(
            not isinstance(row.get(field), str) or not row[field].strip()
            for field in (*ID_FIELDS, *FILE_FIELDS)
        ):
            raise ValueError("manifest row lacks an identity or file path")
        if row.keys() - set((*ID_FIELDS, *FILE_FIELDS, *HASH_FIELDS)):
            raise ValueError("unexpected manifest fields")
        sample = row["sample_id"]
        if sample in result:
            raise ValueError(f"duplicate sample ID: {sample}")
        observations = []
        fingerprints = {field for field in HASH_FIELDS if field in row}
        if (fingerprints or require_fingerprints) and fingerprints != set(HASH_FIELDS):
            raise ValueError(f"{sample}: both source fingerprints are required")
        sample_name = None
        for key in FILE_FIELDS:
            relative_path = Path(row[key])
            path = (root / relative_path).resolve()
            if relative_path.is_absolute() or not path.is_relative_to(root):
                raise ValueError(f"{sample}: source path must be relative and inside the manifest directory")
            relative = path.relative_to(root).as_posix()
            if path in used_files:
                raise ValueError(f"reused source file: {relative}")
            used_files.add(path)
            contents = path.read_bytes()
            if fingerprints:
                expected = row[f"{key}_sha256"]
                if not isinstance(expected, str) or not re.fullmatch("[0-9a-f]{64}", expected):
                    raise ValueError(f"{sample}: invalid SHA-256 for {key}")
                if hashlib.sha256(contents).hexdigest() != expected:
                    raise ValueError(f"{sample}: source fingerprint mismatch for {relative}")
            text = contents.decode("utf-8-sig")
            if key == "info":
                sample_name, items = read_info_document(path, text=text)
                if sample_name is not None and sample_name != sample:
                    raise ValueError(f"{sample}: Info.csv Sample Name disagrees with the manifest")
                if require_fingerprints and sample_name is None:
                    raise ValueError(f"{sample}: Info.csv does not identify the sample")
            else:
                items = read_coverage(path, text=text)
            for item in items:
                item["source"]["file"] = relative
            observations.extend(items)
        result[sample] = {
            "record": {**{field: row[field] for field in ID_FIELDS}, "observations": observations},
            "sample_name_matched": sample_name == sample,
            "fingerprints_matched": bool(fingerprints),
        }
    return result
