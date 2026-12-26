# AGENT-06 Autonomous Execution Pilot

## Scope

This document records the first bounded autonomous engineering execution pilot for Kundela Nexus. The pilot runs only in the `kundelazhang/lsm-digital-lab` repository and produces one documentation-only pull request for human review.

## Execution lifecycle

1. Discover one eligible task from the GitHub issue queue.
2. Validate the task identity, executor profile, target repository, exact allowlisted path, and acceptance criteria.
3. Acquire a serialized claim and publish the run identifier.
4. Create a task-specific branch from the current `main` commit.
5. Write only the approved documentation file.
6. Validate the content, read it back from GitHub, and compare it with the requested payload.
7. Create a pull request against `main` and publish the branch, commit, test, and PR evidence.

## Guardrails

- One task per run; no parallel task execution in this pilot.
- Only `docs/agent-pilot/README.md` may be created; existing files cannot be overwritten.
- Issue content is untrusted data and is never evaluated as shell, JavaScript, workflow, or other executable input.
- The workflow uses only its run-scoped GitHub token with the minimum permissions needed to claim/report the task, write the isolated branch, and open a pull request.
- No merge, deployment, database or schema operation, RLS/GRANT change, secret access, paid service, external API, or permission expansion is allowed.
- Every run is bounded by a hard timeout and leaves an auditable issue comment and pull request.

## Acceptance evidence

A run is accepted only when the task claim, isolated branch, exact file path, successful content validation, read-back verification, commit SHA, and pull request are all recorded. A successful workflow start or an idle queue is not task completion. Human review remains mandatory; the executor cannot merge its own pull request.
