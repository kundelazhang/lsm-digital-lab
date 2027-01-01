"""Experimental Pydantic AI backend adapter used by the opt-in V0 runner."""
from __future__ import annotations

import asyncio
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


def _build_agent_and_owned_client(
    openai_client: AsyncOpenAI | None = None,
) -> tuple[Agent, AsyncOpenAI | None]:
    """Build the agent and return only the client created/owned here."""
    owned_client = None
    api_key = os.environ.get("AGENT06_API_KEY")
    if openai_client is None and not api_key:
        raise RuntimeError("AGENT06_API_KEY is not set")

    base_url = os.environ.get("AGENT06_API_BASE_URL", "https://api.openai.com/v1")
    validate_endpoint(base_url)
    model_name = os.environ.get("AGENT06_MODEL", "gpt-4o-mini")
    if openai_client is None:
        owned_client = AsyncOpenAI(
            base_url=base_url,
            api_key=api_key,
            max_retries=0,
            timeout=60.0,
        )
        openai_client = owned_client

    try:
        provider = OpenAIProvider(openai_client=openai_client)
        model = OpenAIChatModel(model_name, provider=provider)
        agent = Agent(
            model,
            output_type=ToolOutput(ModelResult, max_retries=0),
            retries=0,
            model_settings={"max_retries": 0, "temperature": 0},
            system_prompt=(
                "Return a concise, evidence-grounded result. Do not invent facts; "
                "identify missing information. Provide non-empty summary and result fields."
            ),
        )
        return agent, owned_client
    except BaseException:
        # Construction failed after this adapter created the client.
        if owned_client is not None:
            try:
                asyncio.run(owned_client.close())
            except Exception:
                # Preserve the original construction exception.
                pass
        raise


def build_agent(openai_client: AsyncOpenAI) -> Agent:
    """Build an Agent around a caller-owned client; ownership stays with caller."""
    if openai_client is None:
        raise ValueError("build_agent requires a caller-owned OpenAI client")
    agent, owned_client = _build_agent_and_owned_client(openai_client)
    assert owned_client is None
    return agent


def execute_once(task: dict[str, str]) -> dict[str, str]:
    """Execute one task turn and always close a client created by this adapter."""
    required = ("task_id", "title", "input")
    if any(not isinstance(task.get(key), str) or not task[key].strip() for key in required):
        raise ValueError("task must contain non-empty task_id, title, and input strings")

    agent, owned_client = _build_agent_and_owned_client()
    prompt = (
        f"Task ID: {task['task_id']}\n"
        f"Title: {task['title']}\n"
        f"Input:\n{task['input']}"
    )
    try:
        result = agent.run_sync(prompt)
        output = result.output
        return {"summary": output.summary, "result": output.result}
    finally:
        if owned_client is not None:
            # run_sync has completed (or raised), so its event loop is no longer active.
            asyncio.run(owned_client.close())
