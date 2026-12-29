"""Deterministic tests for the isolated Pydantic AI adapter prototype."""
import unittest
from unittest.mock import patch

from pydantic_ai.models.test import TestModel

import pydantic_adapter


class AdapterTests(unittest.TestCase):
    def test_output_model_rejects_empty_fields(self):
        with self.assertRaises(Exception):
            pydantic_adapter.ModelResult(summary=" ", result="ok")

    def test_output_model_rejects_extra_fields(self):
        with self.assertRaises(Exception):
            pydantic_adapter.ModelResult(summary="ok", result="ok", extra="no")

    def test_execute_once_uses_one_agent_run_and_returns_contract(self):
        fake_agent = unittest.mock.Mock()
        fake_agent.run_sync.return_value.output = pydantic_adapter.ModelResult(
            summary="Test summary", result="Test result"
        )
        with patch.object(pydantic_adapter, "build_agent", return_value=fake_agent):
            result = pydantic_adapter.execute_once({
                "task_id": "TEST-001", "title": "Test", "input": "Input"
            })
        self.assertEqual(result, {"summary": "Test summary", "result": "Test result"})
        fake_agent.run_sync.assert_called_once()

    def test_invalid_task_rejected_before_agent_creation(self):
        with patch.object(pydantic_adapter, "build_agent") as build:
            with self.assertRaises(ValueError):
                pydantic_adapter.execute_once({"task_id": "TEST-001"})
            build.assert_not_called()

    def test_agent_configuration_disables_retry_layers(self):
        with patch.dict("os.environ", {"AGENT06_API_KEY": "test-only"}):
            agent = pydantic_adapter.build_agent()
        self.assertEqual(agent._retries.output, 0)
        self.assertEqual(agent._model_settings["max_retries"], 0)


if __name__ == "__main__":
    unittest.main()
