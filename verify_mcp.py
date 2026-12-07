"""Check the OncoBench tool over the local MCP stdio transport."""

import argparse
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from qc_evaluator import load_samples
from qc_retrieval import SampleLookup


ROOT = Path(__file__).resolve().parent


async def verify(multi_record=False):
    csv_path = ROOT / "qc_samples.csv"
    lookup = SampleLookup(csv_path)
    server = StdioServerParameters(
        command=sys.executable, args=[str(ROOT / "oncobench_mcp.py")] + (["--multi-record"] if multi_record else []),
    )
    async with stdio_client(server) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            names = {"get_sample", "list_samples"} if multi_record else {"get_sample"}
            if {tool.name for tool in tools} != names or len(tools) != len(names):
                raise ValueError("unexpected MCP tool list")
            for sample in load_samples(csv_path):
                result = await session.call_tool("get_sample", {"sample_id": sample.sample_id})
                if result.isError or result.structuredContent != lookup.get_sample(sample.sample_id):
                    raise ValueError(f"MCP response mismatch for {sample.sample_id}")
            invalid = await session.call_tool("get_sample", {"sample_id": "ONC999"})
            if not invalid.isError:
                raise ValueError("unknown sample ID should return an MCP tool error")
            if multi_record:
                for arguments, expected in (
                    ({}, lookup.list_samples()),
                    ({"run_id": "RUN02"}, lookup.list_samples("RUN02")),
                    ({"run_id": "RUN999"}, []),
                ):
                    result = await session.call_tool("list_samples", arguments)
                    if result.isError or result.structuredContent != {"result": expected}:
                        raise ValueError(f"unexpected list_samples result for {arguments}")
    if multi_record:
        print("Verified two MCP tools, exact lookup, and complete and filtered listings.")
    else:
        print("Verified one MCP tool, all ten records, and unknown-ID handling.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--multi-record", action="store_true")
    asyncio.run(verify(parser.parse_args().multi_record))
