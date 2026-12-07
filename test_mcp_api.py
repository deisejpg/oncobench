import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from export_baseline_prompts import build_prompts
from mcp_api import prepare, respond


class McpApiTests(unittest.TestCase):
    def test_assisted_prompt_removes_only_inline_records(self):
        prompts = build_prompts()
        changed, settings = prepare(prompts, {"store": False, "model": "test"})
        for key, prompt in changed.items():
            self.assertNotIn("ONC001,RUN01,320,96,12", prompt)
            self.assertEqual(prompt.split("Sample ID: ")[-1], prompts[key].split("Sample ID: ")[-1])
        self.assertFalse(settings["store"])
        self.assertEqual(settings["tool_choice"], "required")
        self.assertEqual(settings["tools"][0]["name"], "get_sample")

    @unittest.skipUnless(importlib.util.find_spec("mcp"), "MCP SDK is not installed")
    def test_mock_api_round_trip_over_real_stdio(self):
        call_data = {
            "type": "function_call", "name": "get_sample",
            "arguments": '{"sample_id":"ONC009"}', "call_id": "test-call",
        }
        call = SimpleNamespace(**call_data, model_dump=lambda **_: call_data)
        first = SimpleNamespace(
            status="completed", output=[call], model_dump_json=lambda **_: "{}",
        )
        final = object()
        client = Mock()
        client.responses.create.side_effect = [first, final]
        prompts, settings = prepare(build_prompts(), {"store": False})
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertIs(respond(client, root, "Q09", prompts["Q09"], settings), final)
            result = json.loads((root / "Q09.tool-result.json").read_text())
            self.assertIsNone(result["structuredContent"]["mapped_reads_pct"])
            self.assertTrue((root / "Q09.tool-request.json").is_file())
        second = client.responses.create.call_args.kwargs
        self.assertEqual(second["tool_choice"], "none")
        self.assertEqual(second["input"][-2], call_data)
        self.assertEqual(second["input"][-1]["call_id"], "test-call")
        self.assertEqual(json.loads(second["input"][-1]["output"]), result["structuredContent"])
