"""Experimental Pydantic AI adapter; not used by the V0 executor."""
from __future__ import annotations

import os

from run_once import validate_endpoint
from pydantic import BaseModel, ConfigDict, Field
from pydantic_ai import Agent, ToolOutput
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from openai import AsyncOpenAI


class ModelResult(BaseModel):
    """Strict structured response expected from the model."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    summary: str = Field(min_length=1)
    result: str = Field(min_length=1)


def build_agent(openai_client: AsyncOpenAI | None = None) -> Agent:
    """Build a single-turn agent with all retry layers disabled.

    An injected client is supported for deterministic fake-transport tests only.
    """
    api_key = os.environ.get("AGENT06_API_KEY")
    if openai_client is None and not api_key:
        raise RuntimeError("AGENT06_API_KEY is not set")

    base_url = os.environ.get("AGENT06_API_BASE_URL", "https://api.openai.com/v1")
    validate_endpoint(base_url)
    model_name = os.environ.get("AGENT06_MODEL", "gpt-4o-mini")
    # Disable the OpenAI SDK's transport retries explicitly. Agent retries and
    # model-level settings alone are not sufficient evidence for this boundary.
    if openai_client is None:
        openai_client = AsyncOpenAI(
            base_url=base_url,
            api_key=api_key,
            max_retries=0,
            timeout=60.0,
        )
    provider = OpenAIProvider(openai_client=openai_client)
    model = OpenAIChatModel(model_name, provider=provider)

    return Agent(
        model,
        output_type=ToolOutput(ModelResult, max_retries=0),
        retries=0,
        model_settings={"max_retries": 0, "temperature": 0},
        system_prompt=(
            "Return a concise, evidence-grounded result. Do not invent facts; "
            "identify missing information. Provide non-empty summary and result fields."
        ),
    )


def execute_once(task: dict[str, str]) -> dict[str, str]:
    """Execute one task turn. Persistence remains owned by run_once.py."""
    required = ("task_id", "title", "input")
    if any(not isinstance(task.get(key), str) or not task[key].strip() for key in required):
        raise ValueError("task must contain non-empty task_id, title, and input strings")

    agent = build_agent()
    prompt = (
        f"Task ID: {task['task_id']}\n"
        f"Title: {task['title']}\n"
        f"Input:\n{task['input']}"
    )
    result = agent.run_sync(prompt)
    output = result.output
    return {"summary": output.summary, "result": output.result}
