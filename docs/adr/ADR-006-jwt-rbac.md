# ADR-006 — JWT and role/ownership authorization

Status: Accepted

Reconstructed on 2026-11-27. Accepted on 2026-12-29. Owner: Tuấn.

## Context
Different users access different operations; identity must be verified on server.

## Decision
Use bearer JWT and server-side role plus resource ownership checks; restrict public registration.

## Alternatives considered
Server-side sessions or external identity provider.

## Consequences / trade-offs
Token management and security hardening needed before production; no claim of full security coverage.

## Validation
[JWT and role dependencies](../../backend/app/core/security.py) load the active account. TC-001-03, TC-002-02/03, TC-008-02 and TC-017-04 verify registration limits, role and ownership denials and session invalidation. See [RUN-008](../sdd/TEST_EXECUTION_LOG.md#run-008).

## Approval
Team consensus recorded by Khánh on 2026-12-29. [Approval source and scope](../sdd/REVIEW_LOG.md#approvals).
