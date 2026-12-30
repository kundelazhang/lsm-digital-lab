"""Deterministic tests for the isolated Pydantic AI adapter prototype."""
import asyncio
import unittest
from unittest.mock import Mock, patch

import httpx2
from openai import AsyncOpenAI
from pydantic_ai.exceptions import OutputRetriesExceeded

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
        with patch.object(
            pydantic_adapter,
            "_build_agent_and_owned_client",
            return_value=(fake_agent, None),
        ):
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


    def test_openai_sdk_does_not_retry_http_500(self):
        async def run_test():
            requests = []

            def handler(request):
                requests.append(request)
                return httpx2.Response(500, json={"error": {"message": "simulated failure"}}, request=request)

            transport = httpx2.MockTransport(handler)
            http_client = httpx2.AsyncClient(transport=transport)
            async with AsyncOpenAI(
                api_key="test-only",
                base_url="https://api.openai.com/v1",
                http_client=http_client,
                max_retries=0,
            ) as client:
                with self.assertRaises(Exception):
                    await client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": "test"}],
                    )
            self.assertEqual(len(requests), 1, "SDK must make exactly one HTTP attempt")

        asyncio.run(run_test())



    def test_openai_sdk_does_not_retry_http_429(self):
        async def run_test():
            requests = []

            def handler(request):
                requests.append(request)
                return httpx2.Response(
                    429,
                    json={"error": {"message": "simulated rate limit"}},
                    request=request,
                )

            http_client = httpx2.AsyncClient(transport=httpx2.MockTransport(handler))
            async with AsyncOpenAI(
                api_key="test-only",
                base_url="https://api.openai.com/v1",
                http_client=http_client,
                max_retries=0,
            ) as client:
                with self.assertRaises(Exception):
                    await client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": "test"}],
                    )
            self.assertEqual(len(requests), 1, "SDK must not retry HTTP 429")

        asyncio.run(run_test())


    def test_agent_valid_structured_output_succeeds_with_one_request(self):
        async def run_test():
            requests = []

            def handler(request):
                requests.append(request)
                import json
                body = json.loads(request.content)
                tools = body.get("tools", [])
                self.assertTrue(tools, "Pydantic AI must send a structured-output tool")
                tool_name = tools[0]["function"]["name"]
                arguments = json.dumps({
                    "summary": "Deterministic success",
                    "result": "Valid structured result",
                })
                return httpx2.Response(
                    200,
                    json={
                        "id": "chatcmpl-success",
                        "object": "chat.completion",
                        "created": 1,
                        "model": "gpt-4o-mini",
                        "choices": [{
                            "index": 0,
                            "message": {
                                "role": "assistant",
                                "tool_calls": [{
                                    "id": "call_success",
                                    "type": "function",
                                    "function": {
                                        "name": tool_name,
                                        "arguments": arguments,
                                    },
                                }],
                            },
                            "finish_reason": "tool_calls",
                        }],
                    },
                    request=request,
                )

            http_client = httpx2.AsyncClient(transport=httpx2.MockTransport(handler))
            async with AsyncOpenAI(
                api_key="test-only",
                base_url="https://api.openai.com/v1",
                http_client=http_client,
                max_retries=0,
            ) as client:
                agent = pydantic_adapter.build_agent(openai_client=client)
                result = await agent.run("Return a valid deterministic result.")

            self.assertEqual(result.output.summary, "Deterministic success")
            self.assertEqual(result.output.result, "Valid structured result")
            self.assertEqual(len(requests), 1, "Successful Agent run must use one HTTP request")

        asyncio.run(run_test())

    def test_agent_output_validation_failure_does_not_retry_request(self):
        async def run_test():
            requests = []

            def handler(request):
                requests.append(request)
                return httpx2.Response(
                    200,
                    json={
                        "id": "chatcmpl-test",
                        "object": "chat.completion",
                        "created": 1,
                        "model": "gpt-4o-mini",
                        "choices": [{
                            "index": 0,
                            "message": {
                                "role": "assistant",
                                "tool_calls": [{
                                    "id": "call_test",
                                    "type": "function",
                                    "function": {
                                        "name": "final_result",
                                        "arguments": '{"summary":"","result":"invalid empty summary"}',
                                    },
                                }],
                            },
                            "finish_reason": "tool_calls",
                        }],
                    },
                    request=request,
                )

            http_client = httpx2.AsyncClient(transport=httpx2.MockTransport(handler))
            async with AsyncOpenAI(
                api_key="test-only",
                base_url="https://api.openai.com/v1",
                http_client=http_client,
                max_retries=0,
            ) as client:
                agent = pydantic_adapter.build_agent(openai_client=client)
                with self.assertRaises(OutputRetriesExceeded):
                    await agent.run("Return a test result.")

            self.assertEqual(
                len(requests), 1,
                "Invalid structured output must fail without a second model request",
            )

        asyncio.run(run_test())

    def test_agent_configuration_disables_retry_layers(self):
        with patch.dict("os.environ", {"AGENT06_API_KEY": "test-only"}):
            with patch.object(pydantic_adapter, "AsyncOpenAI") as client_cls:
                with patch.object(pydantic_adapter, "OpenAIProvider") as provider_cls:
                    with patch.object(pydantic_adapter, "OpenAIChatModel") as model_cls:
                        with patch.object(pydantic_adapter, "Agent") as agent_cls:
                            pydantic_adapter._build_agent_and_owned_client()
        self.assertEqual(client_cls.call_args.kwargs["max_retries"], 0)
        self.assertEqual(client_cls.call_args.kwargs["timeout"], 60.0)
        self.assertEqual(provider_cls.call_args.kwargs["openai_client"], client_cls.return_value)
        self.assertEqual(model_cls.call_args.kwargs["provider"], provider_cls.return_value)
        self.assertEqual(agent_cls.call_args.kwargs["retries"], 0)
        self.assertEqual(agent_cls.call_args.kwargs["model_settings"]["max_retries"], 0)
        self.assertEqual(agent_cls.call_args.kwargs["output_type"].max_retries, 0)


    def test_adapter_owned_client_closes_when_agent_run_raises(self):
        from unittest.mock import AsyncMock

        fake_client = Mock()
        fake_client.close = AsyncMock()
        fake_agent = Mock()
        fake_agent.run_sync.side_effect = RuntimeError("simulated run failure")
        with patch.object(
            pydantic_adapter,
            "_build_agent_and_owned_client",
            return_value=(fake_agent, fake_client),
        ):
            with self.assertRaises(RuntimeError):
                pydantic_adapter.execute_once({
                    "task_id": "TEST-FAIL", "title": "Failure", "input": "Input"
                })
        fake_client.close.assert_awaited_once()

    def test_adapter_owned_client_closes_when_agent_build_raises(self):
        from unittest.mock import AsyncMock

        fake_client = Mock()
        fake_client.close = AsyncMock()
        with patch.dict("os.environ", {"AGENT06_API_KEY": "test-only"}):
            with patch.object(pydantic_adapter, "AsyncOpenAI", return_value=fake_client):
                with patch.object(
                    pydantic_adapter, "OpenAIProvider", side_effect=RuntimeError("simulated provider build failure")
                ):
                    with self.assertRaisesRegex(RuntimeError, "simulated provider build failure"):
                        pydantic_adapter._build_agent_and_owned_client()
        fake_client.close.assert_awaited_once()

    def test_injected_client_is_not_owned_or_closed_by_builder(self):
        injected = Mock()
        with patch.object(pydantic_adapter, "Agent") as agent_cls:
            agent = pydantic_adapter.build_agent(openai_client=injected)
        self.assertIs(agent, agent_cls.return_value)
        injected.close.assert_not_called()


if __name__ == "__main__":
    unittest.main()
