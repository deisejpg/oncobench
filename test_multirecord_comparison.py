import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from run_multirecord_comparison import SETTINGS, prepare, run_pair
from score_multirecord import DRAFT, read_object, score


class MultiRecordComparisonTests(unittest.TestCase):
    def test_prompts_keep_questions_and_exclude_key(self):
        questions = read_object(DRAFT / "questions.json")
        inline = prepare(questions, assisted=False)
        mcp = prepare(questions, assisted=True)
        for key, question in questions.items():
            self.assertTrue(inline[key].endswith(question + "\n"))
            self.assertTrue(mcp[key].endswith(question + "\n"))
            self.assertIn("ONC001,RUN01,320,96,12", inline[key])
            self.assertNotIn("ONC001,RUN01,320,96,12", mcp[key])
            self.assertNotIn("expected_answers", inline[key] + mcp[key])

    @unittest.skipUnless(importlib.util.find_spec("mcp"), "MCP SDK is not installed")
    def test_pair_saves_score_reports_and_real_mcp_transcript(self):
        questions = read_object(DRAFT / "questions.json")
        answers = read_object(DRAFT / "expected_answers.json")

        def response(output=(), answer=None):
            text = json.dumps(answer) if answer is not None else ""
            return SimpleNamespace(
                model=SETTINGS["model"], status="completed", output=output,
                output_text=text, model_dump_json=lambda **_: json.dumps({"output_text": text}),
            )

        replies = [response(answer=answer) for answer in answers.values()]
        for task_id, answer in answers.items():
            tool_name = "get_sample" if task_id == "M04" else "list_samples"
            arguments = {"sample_id": "ONC999"} if task_id == "M04" else {"run_id": None}
            call = {
                "type": "function_call", "name": tool_name,
                "arguments": json.dumps(arguments), "call_id": f"call-{task_id}",
            }
            item = SimpleNamespace(**call, model_dump=lambda call=call, **_: call)
            replies.extend((response([item]), response(answer=answer)))

        client = Mock()
        client.responses.create.side_effect = replies
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            reports = run_pair(client, root, questions, answers, {})
            self.assertEqual(client.responses.create.call_count, 15)
            self.assertEqual(read_object(root / "comparison.json"), reports)
            for mode in ("inline", "mcp"):
                self.assertEqual(reports[mode]["exact_matches"], 5)
                self.assertEqual(reports[mode], score(answers, read_object(root / mode / "responses.json")))
            self.assertTrue(read_object(root / "mcp/M04.turn-1.mcp.json")["isError"])
            listed = read_object(root / "mcp/M01.turn-1.mcp.json")["structuredContent"]["result"]
            self.assertEqual(len(listed), 10)
        followup = client.responses.create.call_args.kwargs["input"][-1]
        self.assertEqual(followup["call_id"], "call-M05")
        self.assertEqual(len(json.loads(followup["output"])["result"]), 10)
