# AGENT-06 Minimal Executor V0

A deliberately small, single-process proof of the execution path:

`task.json -> one model API call -> validated JSON -> result.md + result.json + run.log`

No Planner/Executor/Reviewer orchestration, GitHub polling, scheduling, branch writes, PR creation, or unattended approval is included.

## Requirements

- Python 3.10+
- An OpenAI-compatible chat-completions endpoint using HTTPS and an API key (HTTP is permitted only for loopback local testing)
- No third-party Python packages

## Run once

```bash
export AGENT06_API_KEY="..."
# Optional: AGENT06_API_URL and AGENT06_MODEL
python run_once.py task.example.json --output runs/example
```

Outputs are written under the selected output directory. `result.json` contains `PASS` or `BLOCKED`; `result.md` is the human-readable artifact; `run.log` receives one JSON line per attempt. Missing credentials, invalid input, network errors, and invalid model output fail closed as `BLOCKED`.

## Local deterministic tests

```bash
python -m unittest -v
```

Tests mock the model call and verify two repeatable successful runs plus invalid-input blocking. They do **not** prove live API connectivity. A live API test requires an explicitly configured key and endpoint.

## Safety boundary

This tool only writes inside the explicitly supplied output directory. It does not read secrets from files, execute generated content, access GitHub, change repository state, deploy, or approve its own result. A human must inspect the artifacts and decide PASS/BLOCKED for downstream work.
