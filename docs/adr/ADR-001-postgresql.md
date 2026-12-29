# ADR-001 — PostgreSQL for relational storage

Status: Accepted

Reconstructed on 2026-11-27. Accepted on 2026-12-29. Owner: Hùng.

## Context
Court/booking/team entities require referential integrity and safe occupancy under concurrent writes.

## Decision
Retain PostgreSQL 16 and Alembic; use SQLite only for lightweight behavior tests.

## Alternatives considered
SQLite for simplicity; MySQL for relational storage but a different overlap strategy; document migration impacts.

## Consequences / trade-offs
PostgreSQL local service and migration privileges are required. SQLite does not supply the same exclusion guarantee.

## Validation
UC-007-AC-03 and TC-007-03 exercised PostgreSQL 16.16 at Alembic 0002_complete. The SQLite regression ran separately. See [RUN-008](../sdd/TEST_EXECUTION_LOG.md#run-008).

## Approval
Team consensus recorded by Khánh on 2026-12-29. [Approval source and scope](../sdd/REVIEW_LOG.md#approvals).
