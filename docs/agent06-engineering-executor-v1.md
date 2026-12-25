# AGENT-06 Engineering Executor V1

## Phase 1 boundary

The executor runs only the fixed `REPO_HEALTH_CHECK` task contract:
- checkout the repository default branch in an ephemeral GitHub-hosted runner;
- validate JavaScript syntax;
- run declared `test` and `build` npm scripts only when present in package.json;
- start the existing Node server locally and perform an HTTP 200 smoke test;
- publish CLAIMED, RUNNING, and COMPLETED/BLOCKED evidence to the task issue.

Issue content is data, never shell input. No command from an issue body is executed.

## Permissions and exclusions

- GitHub token: `contents: read`, `issues: write`.
- Checkout uses `persist-credentials: false`.
- No source edits, commits, pull requests, merges, deployments, secrets, databases, production systems, infrastructure creation, or paid model/API calls.
- The runner is ephemeral; this is not a persistent process.

## Phase 2 preparation (not enabled)

Potential next stage: controlled source changes on a task-specific isolated branch, path allowlists, patch review, mandatory tests, diff limits, and draft PR output. It requires a separate approval before implementation or use.
