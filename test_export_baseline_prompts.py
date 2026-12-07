import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent


class BaselinePromptTests(unittest.TestCase):
    def test_export_from_model_inputs_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = (
                "export_baseline_prompts.py", "QC_POLICY.md", "qc_samples.csv",
                "benchmark/README.md", "benchmark/questions.json",
            )
            (root / "benchmark").mkdir()
            for filename in files:
                shutil.copyfile(ROOT / filename, root / filename)
            output = subprocess.check_output(
                [sys.executable, str(root / "export_baseline_prompts.py")], text=True,
            )
            prompts = json.loads(output)
            tasks = json.loads((root / "benchmark/questions.json").read_text(encoding="utf-8"))
            self.assertEqual(len(prompts), 10)
            self.assertEqual(prompts.keys(), tasks.keys())
            self.assertEqual(len(set(prompts.values())), 10)
            for task_id, task in tasks.items():
                with self.subTest(task_id=task_id):
                    prompt = prompts[task_id]
                    self.assertIn((root / "qc_samples.csv").read_text().strip(), prompt)
                    self.assertIn((root / "QC_POLICY.md").read_text().strip(), prompt)
                    self.assertIn("Return a JSON object", prompt)
                    self.assertNotIn("expected_answers.json", prompt)
                    self.assertNotIn("ANSWER_REVIEW.md", prompt)
                    self.assertTrue(prompt.endswith(
                        f"Sample ID: {task['sample_id']}\nQuestion: {task['question']}\n"
                    ))


if __name__ == "__main__":
    unittest.main()
