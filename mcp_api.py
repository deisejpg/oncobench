"""Connect one model-requested QC lookup to the local OncoBench MCP server."""

import asyncio
import json
import sys
from importlib.metadata import version

from export_baseline_prompts import ROOT
from score_responses import unique_object


def prepare(prompts, settings):
    csv = (ROOT / "qc_samples.csv").read_text(encoding="utf-8").strip()
    inline = f"CSV records\n\n{csv}"
    if any(prompt.count(inline) != 1 for prompt in prompts.values()):
        raise ValueError("expected exactly one inline CSV block per prompt")
    prompts = {
        task_id: prompt.replace(inline, "Retrieve the sample's CSV record using get_sample.", 1)
        for task_id, prompt in prompts.items()
    }
    settings = {
        **settings,
        "tools": [{
            "type": "function",
            "name": "get_sample",
            "description": "Retrieve one fictional CSV record by exact sample ID. Null means missing.",
            "parameters": {
                "type": "object",
                "properties": {"sample_id": {"type": "string"}},
                "required": ["sample_id"],
                "additionalProperties": False,
            },
            "strict": True,
        }],
        "tool_choice": "required",
        "parallel_tool_calls": False,
        "include": ["reasoning.encrypted_content"],
    }
    return prompts, settings


async def lookup(arguments, *, name="get_sample", multi_record=False, opa_pilot=False):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    args = [str(ROOT / "oncobench_mcp.py")]
    if opa_pilot:
        args.append("--opa-pilot")
    elif multi_record:
        args.append("--multi-record")
    server = StdioServerParameters(command=sys.executable, args=args)
    async with stdio_client(server) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            return await session.call_tool(name, arguments)


def respond(client, directory, task_id, prompt, settings):
    history = [{"role": "user", "content": prompt}]
    first = client.responses.create(input=history, **settings)
    (directory / f"{task_id}.tool-request.json").write_text(
        first.model_dump_json(indent=2) + "\n", encoding="utf-8",
    )
    calls = [item for item in first.output if item.type == "function_call"]
    if first.status != "completed" or len(calls) != 1 or calls[0].name != "get_sample":
        raise ValueError(f"{task_id}: expected one completed get_sample call")
    call = calls[0]
    arguments = json.loads(call.arguments, object_pairs_hook=unique_object)
    if not isinstance(arguments, dict) or arguments.keys() != {"sample_id"} or not isinstance(
        arguments["sample_id"], str,
    ):
        raise ValueError(f"{task_id}: invalid get_sample arguments")
    result = asyncio.run(lookup(arguments))
    (directory / f"{task_id}.tool-result.json").write_text(
        result.model_dump_json(by_alias=True, indent=2) + "\n", encoding="utf-8",
    )
    output = {"error": "Sample lookup failed."} if result.isError else result.structuredContent
    if not isinstance(output, dict):
        raise ValueError(f"{task_id}: MCP response did not contain a record")
    history.extend(item.model_dump(exclude_none=True) for item in first.output)
    history.append({
        "type": "function_call_output",
        "call_id": call.call_id,
        "output": json.dumps(output),
    })
    return client.responses.create(input=history, **{**settings, "tool_choice": "none"})


def metadata():
    return {"mcp_sdk": version("mcp"), "condition": "mcp-retrieval"}
