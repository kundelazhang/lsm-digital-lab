# AGENT-06 Minimal Executor V0

A deliberately small, single-process proof of the execution path:

`task.json -> one model API call -> validated JSON -> result.md + result.json + run.log`

No Planner/Executor/Reviewer orchestration, GitHub polling, scheduling, branch writes, PR creation, or unattended approval is included.

## Requirements

- Python 3.10+
- An OpenAI-compatible chat-completions endpoint using HTTPS and an API key (HTTP is permitted only for loopback local testing)
- Default `stdlib` backend: no third-party Python packages
- Experimental `pydantic-ai` backend: install `requirements-experiment.txt`; opt-in only

## Run once

```bash
export AGENT06_API_KEY="..."
# Optional: AGENT06_API_URL and AGENT06_MODEL
python run_once.py task.example.json --output runs/example

# Experimental backend only (install requirements-experiment.txt first)
$env:AGENT06_BACKEND = "pydantic-ai"
$env:AGENT06_API_BASE_URL = "https://api.openai.com/v1"
python run_once.py task.example.json --output runs/pydantic-example
```

Outputs are written under the selected output directory. `result.json` contains `PASS` or `BLOCKED`; `result.md` is the human-readable artifact; `run.log` receives one JSON line per attempt. Missing credentials, invalid input, network errors, and invalid model output fail closed as `BLOCKED`.

## Experimental backend selection

AGENT06_BACKEND defaults to stdlib. Set it to pydantic-ai to opt into the isolated adapter. The adapter is imported lazily, so the default V0 path does not require experimental dependencies. For the Pydantic AI backend, AGENT06_API_BASE_URL is the API root (for example https://api.openai.com/v1), not the full /chat/completions endpoint. The runner remains the sole owner of result.json, result.md, run.log, and BLOCKED recovery for either backend. Unknown backend values fail closed.

The Pydantic AI backend is experimental and has not been live-tested. Supply AGENT06_API_KEY through the local environment; never place it in task JSON or committed files.

## Local deterministic tests

```bash
python -m unittest -v
```

The local Python 3.12 deterministic unittest suite passed **9 tests** (mocked model calls; no live API request). Coverage includes successful artifact and append-only log creation, missing task fields, endpoint scheme/credential validation, model exceptions, Markdown write failures, log write failures, and failed recovery writes. These tests do **not** prove live API connectivity or provider compatibility. A live API test requires an explicitly configured key and endpoint and has not been run.

## Safety boundary

This tool only writes inside the explicitly supplied output directory. It does not read secrets from files, execute generated content, access GitHub, change repository state, deploy, or approve its own result. A human must inspect the artifacts and decide PASS/BLOCKED for downstream work.
