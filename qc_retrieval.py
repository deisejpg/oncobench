"""Read-only lookup of fictional OncoBench sample observations."""

from pathlib import Path
from typing import Optional

from qc_evaluator import COLUMNS, load_samples


class SampleLookup:
    def __init__(self, path: Path):
        self._samples = {sample.sample_id: sample for sample in load_samples(path)}

    def get_sample(self, sample_id: str) -> dict[str, Optional[str]]:
        """Return source values for one exact sample ID, or raise ValueError."""
        try:
            sample = self._samples[sample_id]
        except KeyError:
            raise ValueError(f"unknown sample ID: {sample_id!r}") from None
        row = {}
        for field in COLUMNS:
            value = getattr(sample, field)
            row[field] = None if value is None else str(value)
        return row

    def list_samples(self, run_id: Optional[str] = None) -> list[dict[str, Optional[str]]]:
        """Return observed rows in CSV order, optionally filtered by exact run ID."""
        return [
            self.get_sample(sample.sample_id)
            for sample in self._samples.values()
            if run_id is None or sample.run_id == run_id
        ]
