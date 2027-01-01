import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import run_once


class ExecutorTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

        self.task_file = self.root / "task.json"
        self.task_file.write_text(
            json.dumps({
                "task_id": "TEST-001",
                "title": "Test task",
                "input": "Test input",
            }),
            encoding="utf-8",
        )

        self.output = self.root / "output"

    def mock_result(self, task):
        return {
            "summary": "Test summary",
            "result": "Test result",
        }

    def read_json(self):
        return json.loads(
            (self.output / "result.json").read_text(encoding="utf-8")
        )

    def read_markdown(self):
        return (self.output / "result.md").read_text(encoding="utf-8")

    def test_success_writes_artifacts_and_appends_log(self):
        with patch.object(run_once, "call_model", self.mock_result):
            first = run_once.run(self.task_file, self.output)
            second = run_once.run(self.task_file, self.output)

        self.assertEqual(first["status"], "PASS")
        self.assertEqual(second["status"], "PASS")
        self.assertEqual(self.read_json()["status"], "PASS")
        self.assertIn("Test summary", self.read_markdown())
        self.assertIn("Test result", self.read_markdown())

        log_lines = (self.output / "run.log").read_text(
            encoding="utf-8"
        ).splitlines()
        self.assertEqual(len(log_lines), 2)

    def test_missing_task_field_fails_closed(self):
        self.task_file.write_text(
            json.dumps({"task_id": "TEST-002"}),
            encoding="utf-8",
        )

        result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(self.read_json()["status"], "BLOCKED")
        self.assertIn("Execution blocked", self.read_markdown())

    def test_non_https_remote_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            run_once.validate_endpoint("http://example.com/v1/chat")

    def test_loopback_http_and_https_are_allowed(self):
        run_once.validate_endpoint("http://localhost:8000/v1/chat")
        run_once.validate_endpoint("http://127.0.0.1:8000/v1/chat")
        run_once.validate_endpoint("http://[::1]:8000/v1/chat")
        run_once.validate_endpoint("https://example.com/v1/chat")

    def test_invalid_endpoint_is_rejected(self):
        invalid_urls = [
            "ftp://example.com/api",
            "http:///missing-host",
            "https://user:password@example.com/api",
        ]

        for url in invalid_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    run_once.validate_endpoint(url)

    def test_model_exception_fails_closed(self):
        def fail(task):
            raise RuntimeError("simulated model failure")

        with patch.object(run_once, "call_model", fail):
            result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("RuntimeError: details withheld", result["error"])
        self.assertNotIn("simulated model failure", self.read_json()["error"])
        self.assertEqual(self.read_json()["status"], "BLOCKED")
        self.assertIn("Execution blocked", self.read_markdown())

    def test_markdown_write_failure_fails_closed(self):
        original = run_once.atomic_write

        def fail_markdown(path, content):
            if path.name == "result.md":
                raise OSError("simulated markdown write failure")
            return original(path, content)

        with patch.object(run_once, "call_model", self.mock_result):
            with patch.object(run_once, "atomic_write", fail_markdown):
                result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("OSError: details withheld", result["error"])
        self.assertEqual(self.read_json()["status"], "BLOCKED")

    def test_log_write_failure_downgrades_pass(self):
        with patch.object(run_once, "call_model", self.mock_result):
            with patch.object(
                run_once,
                "append_log",
                side_effect=OSError("simulated log failure"),
            ):
                result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("log_error", result)
        self.assertEqual(self.read_json()["status"], "BLOCKED")
        self.assertIn("Execution blocked", self.read_markdown())
        self.assertIn("log_error", self.read_markdown())

    def test_log_failure_artifact_error_is_redacted(self):
        def fail_log(path, entry):
            raise OSError("secret-token-log-path")

        def fail_artifacts(output_dir, record, title=None):
            if record.get("status") == "BLOCKED":
                raise OSError("secret-token-artifact-path")

        with patch.object(run_once, "call_model", self.mock_result):
            with patch.object(run_once, "append_log", fail_log):
                with patch.object(run_once, "write_artifacts", fail_artifacts):
                    result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["artifact_error"], "OSError: details withheld")
        self.assertNotIn("secret-token", json.dumps(result))

    def test_artifact_failure_is_reported_when_recovery_write_fails(self):
        original = run_once.atomic_write

        def fail_markdown(path, content):
            if path.name == "result.md":
                raise OSError("simulated markdown write failure")

            if path.name == "result.json" and '"status": "BLOCKED"' in content:
                raise OSError("simulated recovery write failure")

            return original(path, content)

        with patch.object(run_once, "call_model", self.mock_result):
            with patch.object(run_once, "atomic_write", fail_markdown):
                result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("artifact_error", result)
        self.assertEqual(
            result["artifact_error"],
            "OSError: details withheld",
        )


    def test_pydantic_backend_dispatches_without_changing_runner_lifecycle(self):
        import sys
        from types import SimpleNamespace

        adapter = SimpleNamespace(execute_once=lambda task: {
            "summary": "Adapter summary",
            "result": "Adapter result",
        })
        with patch.dict(sys.modules, {"pydantic_adapter": adapter}):
            with patch.dict("os.environ", {"AGENT06_BACKEND": "pydantic-ai"}):
                result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "PASS")
        self.assertEqual(self.read_json()["summary"], "Adapter summary")
        self.assertIn("Adapter result", self.read_markdown())
        log = json.loads((self.output / "run.log").read_text(encoding="utf-8"))
        self.assertEqual(log["status"], "PASS")
        self.assertEqual(log["task_id"], "TEST-001")

    def test_pydantic_backend_exception_becomes_blocked_and_logged(self):
        import sys
        from types import SimpleNamespace

        def fail(task):
            raise RuntimeError("simulated adapter failure")

        adapter = SimpleNamespace(execute_once=fail)
        with patch.dict(sys.modules, {"pydantic_adapter": adapter}):
            with patch.dict("os.environ", {"AGENT06_BACKEND": "pydantic-ai"}):
                result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["error"], "RuntimeError: details withheld")
        self.assertEqual(self.read_json()["status"], "BLOCKED")
        log = json.loads((self.output / "run.log").read_text(encoding="utf-8"))
        self.assertEqual(log["status"], "BLOCKED")

    def test_unknown_backend_fails_closed(self):
        with patch.dict("os.environ", {"AGENT06_BACKEND": "unknown"}):
            result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["error"], "ValueError: details withheld")
        self.assertEqual(self.read_json()["status"], "BLOCKED")


    def test_pydantic_backend_end_to_end_uses_one_request_and_writes_artifacts(self):
        import os
        import httpx2
        from openai import AsyncOpenAI
        import pydantic_adapter

        requests = []
        http_clients = []

        def handler(request):
            requests.append(request)
            body = json.loads(request.content)
            tools = body.get("tools", [])
            self.assertTrue(tools, "Agent.run_sync must request structured output")
            tool_name = tools[0]["function"]["name"]
            arguments = json.dumps({
                "summary": "End-to-end summary",
                "result": "End-to-end result",
            })
            return httpx2.Response(
                200,
                json={
                    "id": "chatcmpl-e2e",
                    "object": "chat.completion",
                    "created": 1,
                    "model": "gpt-4o-mini",
                    "choices": [{
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "tool_calls": [{
                                "id": "call_e2e",
                                "type": "function",
                                "function": {"name": tool_name, "arguments": arguments},
                            }],
                        },
                        "finish_reason": "tool_calls",
                    }],
                },
                request=request,
            )

        def client_factory(**kwargs):
            http_client = httpx2.AsyncClient(
                transport=httpx2.MockTransport(handler)
            )
            http_clients.append(http_client)
            return AsyncOpenAI(http_client=http_client, **kwargs)

        env = {
            "AGENT06_BACKEND": "pydantic-ai",
            "AGENT06_API_KEY": "test-only-not-a-real-key",
            "AGENT06_API_BASE_URL": "https://api.openai.com/v1",
            "AGENT06_MODEL": "gpt-4o-mini",
        }
        with patch.dict(os.environ, env):
            with patch.object(pydantic_adapter, "AsyncOpenAI", side_effect=client_factory):
                result = run_once.run(self.task_file, self.output)

        self.assertEqual(result["status"], "PASS", result)
        self.assertEqual(len(requests), 1, "full executor lifecycle must make at most one HTTP request")
        self.assertEqual(self.read_json()["summary"], "End-to-end summary")
        self.assertEqual(self.read_json()["result"], "End-to-end result")
        markdown = self.read_markdown()
        self.assertIn("End-to-end summary", markdown)
        self.assertIn("End-to-end result", markdown)
        log = json.loads((self.output / "run.log").read_text(encoding="utf-8"))
        self.assertEqual(log["task_id"], "TEST-001")
        self.assertEqual(log["status"], "PASS")
        self.assertEqual(len(http_clients), 1)
        self.assertTrue(http_clients[0].is_closed, "adapter-owned HTTP client must be closed")


if __name__ == "__main__":
    unittest.main()