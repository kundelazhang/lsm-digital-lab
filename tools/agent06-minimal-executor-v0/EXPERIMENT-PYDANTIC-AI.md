# AGENT-06 V0 adapter experiment: Pydantic AI

Status: EXPERIMENT ONLY — no production adoption decision.

## Objective

Compare the existing standard-library executor with a minimal Pydantic AI adapter using the same task contract, output contract, and acceptance tests. The experiment must establish whether a framework removes meaningful code/maintenance burden without weakening the single-request, fail-closed boundary.

## Current baseline (branch: agent06/minimal-executor-v0)

The current implementation is deliberately dependency-free and already provides:
- JSON task loading and required-field checks.
- HTTPS-only remote endpoint validation (HTTP only for loopback).
- One explicit HTTP POST in call_model.
- JSON response parsing and non-empty summary / result validation.
- Per-file atomic writes for result.json and result.md.
- Append-only JSONL run.log with fsync.
- Fail-closed BLOCKED results, including artifact/log write failures.
- Mock-based deterministic tests.

Important baseline caveat: the HTTP implementation uses Python's standard library and does not have a third-party SDK retry layer. The current tests must be run locally before this baseline is marked verified.

## Candidate: Pydantic AI

Official documentation:
- https://pydantic.dev/docs/ai/models/openai/
- https://pydantic.dev/docs/ai/models/compatible-apis/
- https://pydantic.dev/docs/ai/core-concepts/output/
- https://pydantic.dev/docs/ai/core-concepts/retries/

Potential reuse:
- Pydantic models and schema validation.
- OpenAI and OpenAI-compatible provider adapters.
- Structured output handling.
- Standardized model/provider abstraction.

Risks to prove, not assume:
- Pydantic AI has multiple retry layers. Output validation retries can trigger another model request; the experiment must set output retries to zero.
- The underlying OpenAI SDK may retry transport failures. Its retry policy must be explicitly disabled for a strict one-wire-attempt policy.
- Some providers' structured-output/tool support differs. Compatibility must be tested against the intended endpoint.
- Pydantic AI adds third-party dependencies and transitive maintenance/security surface.
- A successful framework run does not replace Kundela's own policy gate, artifact persistence, audit record, or human approval.

## Experiment constraints

1. No live API calls in CI or local deterministic tests.
2. No API key in source, fixtures, logs, or GitHub.
3. No automatic retry at either framework output-validation layer or underlying SDK transport layer.
4. No tools, handoffs, delegation, loops, scheduling, GitHub polling, filesystem access by the model, or autonomous side effects.
5. Keep artifact writing and audit logging under the existing executor's control.
6. Do not modify PR #16, main, production, databases, secrets, repository permissions, or deployment settings.
7. No paid service or API call is authorized by this experiment.

## Apples-to-apples acceptance matrix

Both implementations must use the same fixtures and pass equivalent tests:

| Test | Required result |
|---|---|
| Valid task + valid structured response | PASS; same result schema |
| Missing/invalid task fields | BLOCKED before model call |
| Invalid/incomplete model output | BLOCKED; no second model request |
| Simulated provider/network error | BLOCKED; no hidden transport retry |
| Artifact write failure | BLOCKED and surfaced |
| Log write failure | PASS must be downgraded to BLOCKED |
| Output files | result.json + result.md |
| Audit log | one append-only JSONL record per run |
| Secret handling | no key persisted or logged |
| Request count | exactly one outbound request on success; never more than one |

The request-count requirement is strict. If Pydantic AI cannot reliably meet it with documented configuration and a testable transport, it is not suitable for this V0 contract.

## Implementation comparison (source review)

The experiment branch is additive: it does not replace or modify the standard-library V0 executor.

| Concern | Standard-library V0 | Pydantic AI experiment |
|---|---|---|
| Model request | Direct `urllib.request` POST and manual response parsing | Pydantic AI Agent over OpenAI SDK/provider |
| Structured output | JSON object mode + manual required-field checks | `ToolOutput(ModelResult)` + Pydantic validation |
| Retry control | One explicit HTTP request in the current implementation | Explicitly disabled at SDK, Agent, and output-tool layers; request-count tests cover 429, 500, invalid output, and valid output |
| Endpoint validation | HTTPS/loopback and credential checks in V0 | Reuses V0 `validate_endpoint` before client creation |
| Artifact persistence | `result.json`, `result.md`, atomic per-file writes | Not implemented in the adapter; must remain in V0 runner |
| Audit log | Append-only `run.log`, flush + fsync | Not implemented in the adapter; must remain in V0 runner |
| Failure handling | BLOCKED record and artifact/log recovery paths | Agent exceptions propagate; adapter-to-runner mapping is not yet integrated |
| Dependencies | Python standard library only | Pydantic AI, Pydantic, OpenAI SDK and transitive dependencies |
| Tests | 9 V0 tests | 9 adapter tests (latest user-reported local run) |

Preliminary assessment: Pydantic AI reduces custom model-protocol and output-validation code, but it does not replace the V0 execution lifecycle. The experiment adds dependencies and a second adapter path. A follow-on lifecycle branch now wires the adapter behind an explicit opt-in backend selector while retaining the V0 runner as the sole owner of artifact writing, append-only audit logging, and BLOCKED recovery; this integration still requires local test confirmation. Therefore, the evidence supports the retry/structured-output capability, not adoption as a complete executor.

## Decision criteria

Adopt Pydantic AI only if it:
- Passes the full equivalent test suite, including a request-counting fake transport.
- Has a materially smaller or clearer adapter than the standard-library baseline.
- Does not add disproportionate dependency/security/maintenance cost.
- Preserves provider configurability without weakening endpoint validation.
- Has clear documented control of all retry layers.

Otherwise retain the existing standard-library implementation and reuse only narrowly useful components (for example Pydantic validation if it proves worthwhile).

## Current status

- Experiment branch created from agent06/minimal-executor-v0; PR #17 remains Draft and unmerged.
- Pydantic AI adapter uses `ToolOutput(ModelResult, max_retries=0)`, Agent `retries=0`, model `max_retries=0`, and an explicitly injected `AsyncOpenAI(max_retries=0)` client.
- Adapter accepts an injected AsyncOpenAI client only to support deterministic fake-transport integration tests; normal construction still requires `AGENT06_API_KEY` and validates the endpoint.
- Local user-reported evidence on commit `7e75279`: 6/6 tests passed, including exactly one HTTP attempt for a simulated 500 response.
- User-reported local result on commit `7ad8dd9`: 8/8 tests passed, including simulated HTTP 429/500 and malformed structured output through the actual Agent path; the latter raised `OutputRetriesExceeded` after exactly one HTTP request.
- User-reported local result on commit `e804d73`: 9/9 adapter tests passed. This includes the valid structured-output Agent path (dynamic tool-name capture and exactly one HTTP request), invalid structured output (exactly one request), and HTTP 429/500 (exactly one request).
- Source comparison against the standard-library V0 is documented above. The follow-on lifecycle prototype routes the opt-in adapter through the V0 artifact, append-only log, and BLOCKED recovery path. Owner reported 21/21 combined local deterministic tests passing on Python 3.12.10 / Pydantic AI 2.85.0. No adoption decision is made.
- No live API request made; no API key required by the fake-transport tests.
- No merge, deployment, database, secret, repository-permission, or production action.


## Lifecycle integration prototype (follow-on branch)

Branch: experiment/agent06-pydantic-v0-lifecycle (based on this experiment branch).

- AGENT06_BACKEND defaults to stdlib; pydantic-ai must be explicitly selected.
- Adapter import is lazy, preserving the dependency-free default path.
- Both backends return the same summary/result contract into the existing V0 run() lifecycle.
- Existing runner owns result.json/result.md writes, append-only run.log, and BLOCKED recovery; adapter does not write files or logs.
- Unknown backend values fail closed.
- Added runner-level tests for adapter success flowing through artifacts/log, adapter exceptions becoming BLOCKED and logged, and unknown backend rejection.
- README documents the opt-in path and distinct API-root setting (AGENT06_API_BASE_URL) for the adapter.
- No live API calls, no key in repository, no production changes.

Owner-local validation (reported 2026-12-29):
`python -m unittest -v test_run_once test_pydantic_adapter`
Result: 21 tests passed (12 runner + 9 adapter), 0 failures, 0 errors; 0.603 seconds; Python 3.12.10 / Pydantic AI 2.85.0. The tests use deterministic fake transports and do not make live API calls. This is owner-reported local evidence, not a GitHub Actions run.

## Second-pass lifecycle review

- Review found that the Pydantic AI backend did not set an explicit SDK request timeout, unlike the stdlib backend's bounded HTTP request.
- The adapter now configures the OpenAI SDK timeout to 60 seconds while keeping SDK retries disabled; the configuration test asserts both values.
- Owner-local rerun of the combined suite is required after this change. The previously reported 21/21 result predates this timeout hardening and does not validate the latest commit.
- No live API call was made. PR remains experimental and Draft.
