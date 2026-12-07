"""Expose the fictional CSV through local read-only MCP tools."""

import argparse
from pathlib import Path
from typing import Any, Optional

from mcp.server.fastmcp import FastMCP

from qc_retrieval import SampleLookup


lookup = SampleLookup(Path(__file__).resolve().with_name("qc_samples.csv"))
server = FastMCP("OncoBench")


@server.tool()
def get_sample(sample_id: str) -> dict[str, Optional[str]]:
    """Retrieve one fictional QC record by exact sample ID. Null means missing."""
    return lookup.get_sample(sample_id)


def list_samples(run_id: Optional[str] = None) -> list[dict[str, Optional[str]]]:
    """List fictional QC records in CSV order. An optional run ID filters by exact match."""
    return lookup.list_samples(run_id)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--multi-record", action="store_true", help="also expose list_samples")
    modes.add_argument("--opa-pilot", action="store_true", help="expose only fictional OPA sample lookup")
    args = parser.parse_args()
    if args.multi_record:
        server.tool()(list_samples)
    if args.opa_pilot:
        from opa_pilot import records

        samples = records()
        server = FastMCP("OncoBench OPA pilot")

        @server.tool()
        def get_opa_sample(sample_id: str) -> dict[str, Any]:
            """Return fictional OPA observations and citations by exact sample ID."""
            if sample_id not in samples:
                raise ValueError(f"unknown sample ID: {sample_id}")
            return samples[sample_id]
    server.run(transport="stdio")
