#!/usr/bin/env python3
"""Minimal single-task executor. Standard-library only."""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

REQUIRED_TASK_FIELDS = {"task_id", "title", "input"}
RESULT_FIELDS = ("summary", "result")


def load_task(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not REQUIRED_TASK_FIELDS.issubset(data):
        raise ValueError(
            f"task JSON must contain: {', '.join(sorted(REQUIRED_TASK_FIELDS))}"
        )

    for key in REQUIRED_TASK_FIELDS:
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError(f"{key} must be a non-empty string")

    return data


def validate_endpoint(endpoint: str) -> None:
    try:
        parsed = urlsplit(endpoint)
        hostname = parsed.hostname
        _ = parsed.port
    except ValueError as exc:
        raise ValueError(f"invalid AGENT06_API_URL: {exc}") from exc

    if not hostname or parsed.username or parsed.password:
        raise ValueError(
            "AGENT06_API_URL must be absolute and contain no embedded credentials"
        )

    scheme = parsed.scheme.lower()

    if scheme == "https":
        return

    if scheme == "http" and hostname.lower() in {
        "localhost", "127.0.0.1", "::1"
    }:
        return

    raise ValueError(
        "AGENT06_API_URL must use HTTPS; HTTP is allowed only for loopback"
    )


def call_model(task: dict[str, Any]) -> dict[str, str]:
    """Dispatch to the selected backend; stdlib remains the default."""
    backend = os.environ.get("AGENT06_BACKEND", "stdlib").strip().lower()
    if backend == "pydantic-ai":
        # Lazy import keeps the default V0 path dependency-free.
        from pydantic_adapter import execute_once
        return execute_once(task)
    if backend != "stdlib":
        raise ValueError(f"unsupported AGENT06_BACKEND: {backend}")

    api_key = os.environ.get("AGENT06_API_KEY")

    if not api_key:
        raise RuntimeError("AGENT06_API_KEY is not set")

    endpoint = os.environ.get(
        "AGENT06_API_URL",
        "https://api.openai.com/v1/chat/completions",
    )
    validate_endpoint(endpoint)

    payload = {
        "model": os.environ.get("AGENT06_MODEL", "gpt-4o-mini"),
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": (
                    "Return only a JSON object with non-empty string fields: "
                    "summary and result. Do not invent facts; identify missing information."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        key: task[key]
                        for key in ("task_id", "title", "input")
                    },
                    ensure_ascii=False,
                ),
            },
        ],
    }

    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        response_data = json.loads(response.read().decode("utf-8"))

    result = json.loads(
        response_data["choices"][0]["message"]["content"]
    )

    if not isinstance(result, dict) or any(
        not isinstance(result.get(key), str) or not result[key].strip()
        for key in RESULT_FIELDS
    ):
        raise ValueError(
            "model output must contain non-empty string fields: summary, result"
        )

    return {key: result[key].strip() for key in RESULT_FIELDS}


def atomic_write(path: Path, content: str) -> None:
    temp_name = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temp_name = handle.name
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())

        Path(temp_name).replace(path)
        temp_name = None

    finally:
        if temp_name:
            try:
                Path(temp_name).unlink(missing_ok=True)
            except OSError:
                pass


def artifact_text(
    record: dict[str, Any],
    title: str | None = None,
) -> tuple[str, str]:
    json_text = json.dumps(
        record,
        ensure_ascii=False,
        indent=2,
    ) + "\n"

    if record["status"] == "PASS":
        md_text = (
            f"# {title or 'Task result'}\n\n"
            f"**Task:** `{record['task_id']}`\n\n"
            f"## Summary\n\n{record['summary']}\n\n"
            f"## Result\n\n{record['result']}\n"
        )
    else:
        md_text = (
            f"# Execution blocked\n\n"
            f"**Task:** `{record['task_id']}`\n\n"
            f"**Reason:** `{record.get('error', 'Unknown error')}`\n"
        )

        for field in ("artifact_error", "log_error"):
            if record.get(field):
                md_text += f"\n**{field}:** `{record[field]}`\n"

    return json_text, md_text


def write_artifacts(
    output_dir: Path,
    record: dict[str, Any],
    title: str | None = None,
) -> None:
    json_text, md_text = artifact_text(record, title)

    # Atomic per file; the JSON/Markdown pair is not a cross-file transaction.
    atomic_write(output_dir / "result.json", json_text)
    atomic_write(output_dir / "result.md", md_text)


def append_log(path: Path, entry: dict[str, Any]) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def safe_error(exc: Exception) -> str:
    """Persist exception class only; third-party messages may contain secrets or payloads."""
    return f"{type(exc).__name__}: details withheld"


def run(task_path: Path, output_dir: Path) -> dict[str, Any]:
    started = time.time()
    task_id = "unknown"
    title = None
    status = "BLOCKED"

    record: dict[str, Any] = {
        "task_id": task_id,
        "status": status,
        "error": "Execution did not complete",
    }

    try:
        output_dir.mkdir(parents=True, exist_ok=True)

        task = load_task(task_path)
        task_id = task["task_id"]
        title = task["title"]

        result = call_model(task)

        record = {
            "task_id": task_id,
            "status": "PASS",
            **result,
        }
        status = "PASS"

        write_artifacts(output_dir, record, title)

    except Exception as exc:
        status = "BLOCKED"
        record = {
            "task_id": task_id,
            "status": status,
            "error": safe_error(exc),
        }

        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            write_artifacts(output_dir, record)

        except Exception as artifact_exc:
            record["artifact_error"] = (
                safe_error(artifact_exc)
            )

            try:
                atomic_write(
                    output_dir / "result.json",
                    json.dumps(
                        record,
                        ensure_ascii=False,
                        indent=2,
                    ) + "\n",
                )
            except Exception:
                pass

    try:
        output_dir.mkdir(parents=True, exist_ok=True)

        append_log(
            output_dir / "run.log",
            {
                "task_id": task_id,
                "status": status,
                "elapsed_seconds": round(time.time() - started, 3),
            },
        )

    except Exception as log_exc:
        record["log_error"] = (
            safe_error(log_exc)
        )

        if status == "PASS":
            status = "BLOCKED"
            record["status"] = status
            record["error"] = "Run log could not be written"

            try:
                write_artifacts(output_dir, record)
            except Exception as artifact_exc:
                record["artifact_error"] = (
                    f"{type(artifact_exc).__name__}: {artifact_exc}"
                )

    return record


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Run one task once; no scheduling or GitHub integration."
        )
    )
    parser.add_argument("task_json", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/latest"),
    )

    args = parser.parse_args()
    result = run(args.task_json, args.output)

    print(json.dumps(result, ensure_ascii=False, indent=2))

    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    sys.exit(main())