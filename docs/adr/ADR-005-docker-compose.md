# ADR-005 — Docker Compose local development

Status: Accepted

Reconstructed on 2026-11-27. Accepted on 2026-12-29. Owner: Tuấn.

## Context
Members need repeatable environment without configuring each dependency manually.

## Decision
Keep database/backend/frontend in one local Compose stack; local volumes independent by default.

## Alternatives considered
Native install of Python, Node and PostgreSQL; hosted shared stack.

## Consequences / trade-offs
Docker Desktop/Engine required; local DB is not shared; clean clone must be checked.

## Validation
The [Compose stack](../../compose.yaml) starts PostgreSQL, then the backend with migrations and seed, then Nginx after API readiness. The clean local run exercised UC-003/004/007 and the tournament routes. See [RUN-008](../sdd/TEST_EXECUTION_LOG.md#run-008).

## Approval
Team consensus recorded by Khánh on 2026-12-29. [Approval source and scope](../sdd/REVIEW_LOG.md#approvals).
