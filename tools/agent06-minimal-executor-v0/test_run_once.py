import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import run_once

class MinimalExecutorTests(unittest.TestCase):
    def test_mocked_success_writes_three_artifacts(self):
        for attempt in (1, 2):
            with self.subTest(attempt=attempt), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                task = root / "task.json"
                task.write_text(json.dumps({"task_id":"NX-A06-V0-001", "title":"Test task", "input":"Summarize this."}), encoding="utf-8")
                with patch.object(run_once, "call_model", return_value={"summary":"Mock summary", "result":"Mock result"}):
                    result = run_once.run(task, root / "out")
                self.assertEqual(result["status"], "PASS")
                self.assertEqual(json.loads((root / "out/result.json").read_text())["result"], "Mock result")
                self.assertIn("Mock summary", (root / "out/result.md").read_text())
                self.assertEqual(len((root / "out/run.log").read_text().splitlines()), 1)

    def test_missing_task_field_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task = root / "task.json"
            task.write_text('{"task_id":"x"}', encoding="utf-8")
            result = run_once.run(task, root / "out")
            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("must be an object", result["error"])

    def test_non_https_remote_endpoint_is_rejected(self):
        task = {"task_id": "x", "title": "t", "input": "i"}
        with patch.dict("os.environ", {"AGENT06_API_KEY": "test-key", "AGENT06_API_URL": "http://example.com/v1/chat/completions"}):
            with self.assertRaisesRegex(ValueError, "must use HTTPS"):
                run_once.call_model(task)

if __name__ == "__main__":
    unittest.main()
