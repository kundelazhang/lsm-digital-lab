# AGENT-06 Autonomous Execution Pilot

## Scope

This document records the first bounded autonomous engineering execution pilot for Kundela Nexus. The pilot was limited to one documentation-only task in `kundelazhang/lsm-digital-lab`. The runner claimed the task, created an isolated branch, wrote the single allowlisted file, validated it, read it back from GitHub, and committed it.

The runner did **not** create the pull request. The repository's existing GitHub Actions policy rejected the runner's PR creation request with HTTP 403. The already-authorized GitHub integration then created Draft PR #9 as a controlled handoff for human review.

## Execution lifecycle

1. Discover one eligible task from the GitHub issue queue.
2. Validate the fixed task identity, executor profile, target repository, exact allowlisted path, and acceptance criteria.
3. Acquire a serialized claim and publish the run identifier.
4. Create a task-specific branch from the current `main` commit.
5. Write only the approved documentation file.
6. Validate the content, read it back from GitHub, compare it with the requested payload, and commit it.
7. Publish the branch, commit, validation, and read-back evidence. A separately authorized GitHub integration opens the Draft PR handoff; human review remains mandatory.

## Guardrails

- One task per run; no parallel task execution in this pilot.
- Only `docs/agent-pilot/README.md` may be created; existing files cannot be overwritten.
- Issue content is untrusted data and is never evaluated as shell, JavaScript, workflow, or other executable input.
- The Actions runner uses a run-scoped GitHub token to claim/report the task and write the isolated branch. The repository's existing policy blocks Actions-originated PR creation; the PR handoff is performed separately by the already-authorized GitHub integration.
- No merge, deployment, database or schema operation, RLS/GRANT change, secret access, paid service, external API, or permission expansion is allowed.
- Every run is bounded by a hard timeout and leaves auditable task evidence. A Draft PR is a review handoff, not approval to merge.

## Acceptance evidence

The runner portion is evidenced by task claim, isolated branch, exact file path, successful content validation, byte-for-byte read-back verification, and commit SHA. The PR handoff is evidenced separately and must not be attributed to the runner.

- Workflow run: https://github.com/kundelazhang/lsm-digital-lab/actions/runs/51909165011
- Task commit: `a96c6dde15c6e1392d7c02d161fdb9b343b65d6b`
- Controlled Draft PR handoff: https://github.com/kundelazhang/lsm-digital-lab/pull/9

A successful workflow start or an idle queue is not task completion. Human review remains mandatory; the executor cannot merge its own pull request.
