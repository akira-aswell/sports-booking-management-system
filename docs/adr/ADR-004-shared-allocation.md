# ADR-004 — Shared court allocation and overlap protection

Status: Accepted

Reconstructed on 2026-11-27. Accepted on 2026-12-29. Owner: Hùng.

## Context
Reservations and tournament matches compete for the same court; check-then-insert alone can race.

## Decision
Use one allocation row per booking or match, half-open time range, active flag, per-court row lock and PostgreSQL GiST exclusion.

## Alternatives considered
Separate booking/match exclusion constraints (miss cross-context overlap); application-only precheck (race); time-slot buckets (less flexible).

## Consequences / trade-offs
Requires btree_gist; conflicts mapped to 409; buffer policy and cross-module tests essential.

## Validation
UC-007-AC-03 and UC-014-AC-03/05 exercise the [shared service](../../backend/app/services/scheduling.py) and [migration](../../backend/alembic/versions/0002_complete.py). PostgreSQL returned one winner from 50 requests. Booking–match and match–match conflicts returned 409. See [RUN-008](../sdd/TEST_EXECUTION_LOG.md#run-008).

## Approval
Team consensus recorded by Khánh on 2026-12-29. [Approval source and scope](../sdd/REVIEW_LOG.md#approvals).
