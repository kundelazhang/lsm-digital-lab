"""Deterministic tests for the isolated Pydantic AI adapter prototype."""
import unittest
from unittest.mock import Mock, patch

import pydantic_adapter


class AdapterTests(unittest.TestCase):
    def test_output_model_rejects_empty_fields(self):
        with self.assertRaises(Exception):
            pydantic_adapter.ModelResult(summary=" ", result="ok")

    def test_output_model_rejects_extra_fields(self):
        with self.assertRaises(Exception):
            pydantic_adapter.ModelResult(summary="ok", result="ok", extra="no")

    def test_execute_once_uses_one_agent_run_and_returns_contract(self):
        fake_agent = Mock()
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
            with patch.object(pydantic_adapter, "OpenAIProvider") as provider_cls:
                with patch.object(pydantic_adapter, "OpenAIChatModel") as model_cls:
                    with patch.object(pydantic_adapter, "Agent") as agent_cls:
                        pydantic_adapter.build_agent()
        self.assertEqual(provider_cls.call_args.kwargs["base_url"], "https://api.openai.com/v1")
        self.assertEqual(model_cls.call_args.kwargs["provider"], provider_cls.return_value)
        self.assertEqual(agent_cls.call_args.kwargs["retries"], 0)
        self.assertEqual(agent_cls.call_args.kwargs["model_settings"]["max_retries"], 0)


if __name__ == "__main__":
    unittest.main()
