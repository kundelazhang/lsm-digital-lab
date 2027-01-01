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

Important baseline caveats:
- JSON and Markdown are each written atomically, but the pair is not a cross-file transaction. A failure between writes can leave the two artifacts at different states.
- run.log currently records task_id, status, and elapsed_seconds only. It is append-only in normal operation, but has no run ID, timestamp, source commit/version, artifact hashes, or tamper-evidence mechanism. Do not describe it as a complete or tamper-proof audit trail.
- The HTTP implementation uses Python's standard library and does not have a third-party SDK retry layer.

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
- OpenAI-compatible services are not necessarily behaviorally interchangeable. Strict structured output / tool calling, request formats, endpoint paths, model names, and response semantics vary by provider and model. The current fake-transport tests establish behavior against the mocked OpenAI Chat Completions contract only; they do not establish compatibility with arbitrary providers.
- Any provider/model intended for use must have its own documented contract fixture and compatibility test. A live provider test would require separate explicit authorization and a user-managed key; none is authorized or performed by this experiment.
- Pydantic AI adds third-party dependencies and transitive maintenance/security surface.
- A successful framework run does not replace Kundela's own policy gate, artifact persistence, audit record, or human approval.

## Experiment constraints

1. No live API calls in CI or local deterministic tests.
2. No API key in source, fixtures, logs, or GitHub.
3. No automatic retry at either framework output-validation layer or underlying SDK transport layer.
4. No tools, handoffs, delegation, loops, scheduling, GitHub polling, filesystem access by the model, or autonomous side effects.
5. Keep artifact writing and run logging under the existing executor's control.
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
| Run log | one append-only JSONL record per run attempt |
| Secret handling | no key persisted or logged |
| Request count | exactly one outbound request on success; never more than one |

The request-count requirement is strict. If Pydantic AI cannot reliably meet it with documented configuration and a testable transport, it is not suitable for this V0 contract.

## Implementation comparison (source review)

The experiment branch is additive: it does not replace or modify the standard-library V0 executor.

| Concern | Standard-library V0 | Pydantic AI experiment |
|---|---|---|
| Model request | Direct urllib.request POST and manual response parsing | Pydantic AI Agent over OpenAI SDK/provider |
| Structured output | JSON object mode + manual required-field checks | ToolOutput(ModelResult) + Pydantic validation |
| Retry control | One explicit HTTP request in the current implementation | Explicitly disabled at SDK, Agent, and output-tool layers; request-count tests cover 429, 500, invalid output, and valid output |
| Endpoint validation | HTTPS/loopback and credential checks in V0 | Reuses V0 validate_endpoint before client creation |
| Artifact persistence | result.json and result.md, atomic per-file writes | Not implemented in the adapter; remains owned by V0 runner |
| Run log | Append-only run.log, flush + fsync; limited fields and no tamper evidence | Not implemented in the adapter; remains owned by V0 runner |
| Failure handling | BLOCKED record and artifact/log recovery paths | Agent exceptions propagate; runner maps them to BLOCKED |
| Dependencies | Python standard library only | Pydantic AI, Pydantic, OpenAI SDK and transitive dependencies |

The JSON/Markdown pair is not transactionally atomic. The log is not a complete audit evidence chain. These are known V0 lifecycle limitations, not features supplied by Pydantic AI.

Preliminary assessment: Pydantic AI reduces custom model-protocol and output-validation code, but it does not replace the V0 execution lifecycle. The follow-on lifecycle branch wires the adapter behind an explicit opt-in backend selector while retaining the V0 runner as the owner of artifact writing, run logging, and BLOCKED recovery. This is an integration prototype, not an adoption decision.

## Decision criteria

Adopt Pydantic AI only if it:
- Passes the full equivalent test suite, including a request-counting fake transport.
- Has a materially smaller or clearer adapter than the standard-library baseline.
- Does not add disproportionate dependency/security/maintenance cost.
- Preserves endpoint validation.
- Has clear documented control of all retry layers.
- Passes a separately authorized compatibility test for each intended provider/model; OpenAI-compatible branding alone is insufficient.

Otherwise retain the existing standard-library implementation and reuse only narrowly useful components (for example Pydantic validation if it proves worthwhile).

## Current status

- Experiment branch created from agent06/minimal-executor-v0; PR #17 remains Draft and unmerged.
- Lifecycle prototype branch: experiment/agent06-pydantic-v0-lifecycle; PR #18 remains Draft, open, and unmerged.
- Pydantic AI adapter uses ToolOutput(ModelResult, max_retries=0), Agent retries=0, model max_retries=0, and an explicitly injected AsyncOpenAI(max_retries=0, timeout=60.0) client.
- Adapter accepts an injected AsyncOpenAI client for deterministic fake-transport tests; normal construction requires AGENT06_API_KEY and validates AGENT06_API_BASE_URL.
- The adapter's fake transport tests establish one-request behavior for the tested OpenAI Chat Completions request/response contract. They do not prove live connectivity or compatibility with other providers/models.
- Owner-reported local validation on commit `09a3e354607c4927421576faf354bb00eef3e002`: 25 tests passed, 0 failures, 0 errors, 0.461 seconds. Tests used fake transports; no live API call or key was used. This is local evidence, not a GitHub Actions run. The subsequent P1 construction-failure cleanup adds one regression test; validation on the resulting commit is pending.
- Latest P1 lifecycle fix is being validated on the current experiment branch; the last Owner-confirmed local test SHA remains `09a3e354607c4927421576faf354bb00eef3e002`. No GitHub Actions result has yet been verified for the new fix.
- No independent PR review is recorded at review time.
- P1 follow-up: adapter-owned AsyncOpenAI client cleanup now covers Provider/Model/Agent construction exceptions; a regression test asserts the owned client's async close is awaited exactly once. Local validation of this follow-up is pending.
- No merge, deployment, database, secret, repository-permission, paid-resource, or production action.
- No decision to adopt Pydantic AI has been made.
