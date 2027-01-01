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

AGENT06_BACKEND defaults to stdlib. Set it to pydantic-ai to opt into the isolated adapter. The adapter is imported lazily, so the default V0 path does not require experimental dependencies. For the Pydantic AI backend, AGENT06_API_BASE_URL is the API root (for example https://api.openai.com/v1), not the full /chat/completions endpoint. The runner remains the owner of result.json, result.md, run.log, and BLOCKED recovery for either backend. Unknown backend values fail closed.

The Pydantic AI backend is experimental and has not been live-tested. Fake-transport tests cover the mocked OpenAI Chat Completions contract only; they do not prove compatibility with arbitrary OpenAI-compatible providers or models. Supply AGENT06_API_KEY through the local environment; never place it in task JSON or committed files.

## Local deterministic tests

```bash
python -m unittest -v test_run_once test_pydantic_adapter
```

Owner-reported local result on commit `09a3e354607c4927421576faf354bb00eef3e002`: 25 tests passed, 0 failures, 0 errors. This is local evidence, not a GitHub Actions result. A subsequent P1 client-construction cleanup change adds another regression test; validation on the resulting commit is pending. Tests use deterministic fake transports and do not make live API calls. They do not establish live provider connectivity or general provider compatibility.

## Known lifecycle limitations

- result.json and result.md are each written atomically, but the pair is not a cross-file transaction. A failure between writes can leave their states inconsistent.
- run.log is append-only JSONL with task_id, status, and elapsed_seconds. It has no run ID, timestamp, source commit/version, artifact hashes, or tamper-evidence mechanism; do not treat it as a complete audit trail.

## Safety boundary

This tool only writes inside the explicitly supplied output directory. It does not read secrets from files, execute generated content, access GitHub, change repository state, deploy, or approve its own result. A human must inspect the artifacts and decide PASS/BLOCKED for downstream work.
