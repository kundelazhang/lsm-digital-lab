#!/usr/bin/env python3
"""Minimal single-task executor. Uses only the Python standard library."""
from __future__ import annotations
import argparse
import json
import os
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

REQUIRED_TASK_FIELDS = {"task_id", "title", "input"}


def load_task(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not REQUIRED_TASK_FIELDS.issubset(data):
        raise ValueError(f"task JSON must be an object containing: {', '.join(sorted(REQUIRED_TASK_FIELDS))}")
    for key in REQUIRED_TASK_FIELDS:
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError(f"{key} must be a non-empty string")
    return data


def call_model(task: dict[str, Any]) -> dict[str, str]:
    """Call an OpenAI-compatible chat completions endpoint."""
    api_key = os.environ.get("AGENT06_API_KEY")
    if not api_key:
        raise RuntimeError("AGENT06_API_KEY is not set")
    endpoint = os.environ.get("AGENT06_API_URL", "https://api.openai.com/v1/chat/completions")
    from urllib.parse import urlsplit
    parsed = urlsplit(endpoint)
    local_http = parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and not local_http:
        raise ValueError("AGENT06_API_URL must use HTTPS (HTTP is allowed only for loopback local testing)")
    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("AGENT06_API_URL must be an absolute URL without embedded credentials")
    model = os.environ.get("AGENT06_MODEL", "gpt-4o-mini")
    payload = {
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": "Return only a JSON object with non-empty string fields: summary and result. Do not invent facts; identify missing information."},
            {"role": "user", "content": json.dumps({"task_id": task["task_id"], "title": task["title"], "input": task["input"]}, ensure_ascii=False)},
        ],
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        response_data = json.loads(response.read().decode("utf-8"))
    content = response_data["choices"][0]["message"]["content"]
    result = json.loads(content)
    if not isinstance(result, dict) or any(not isinstance(result.get(k), str) or not result[k].strip() for k in ("summary", "result")):
        raise ValueError("model output must contain non-empty string fields: summary, result")
    return {"summary": result["summary"].strip(), "result": result["result"].strip()}


def run(task_path: Path, output_dir: Path) -> dict[str, Any]:
    started = time.time()
    task_id = "unknown"
    output_dir.mkdir(parents=True, exist_ok=True)
    log_path = output_dir / "run.log"
    try:
        task = load_task(task_path)
        task_id = task["task_id"]
        result = call_model(task)
        record = {"task_id": task_id, "status": "PASS", "summary": result["summary"], "result": result["result"]}
        (output_dir / "result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (output_dir / "result.md").write_text(f"# {task['title']}\n\n**Task:** `{task_id}`\n\n## Summary\n\n{result['summary']}\n\n## Result\n\n{result['result']}\n", encoding="utf-8")
        status = "PASS"
        return record
    except Exception as exc:
        status = "BLOCKED"
        record = {"task_id": task_id, "status": status, "error": f"{type(exc).__name__}: {exc}"}
        (output_dir / "result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (output_dir / "result.md").write_text(f"# Execution blocked\n\n**Task:** `{task_id}`\n\n**Reason:** `{record['error']}`\n", encoding="utf-8")
        return record
    finally:
        elapsed = time.time() - started
        with log_path.open("a", encoding="utf-8") as log:
            log.write(json.dumps({"task_id": task_id, "status": locals().get("status", "BLOCKED"), "elapsed_seconds": round(elapsed, 3)}, ensure_ascii=False) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run one task once; no scheduling or GitHub integration.")
    parser.add_argument("task_json", type=Path)
    parser.add_argument("--output", type=Path, default=Path("runs/latest"))
    args = parser.parse_args()
    result = run(args.task_json, args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PASS" else 2

if __name__ == "__main__":
    sys.exit(main())
