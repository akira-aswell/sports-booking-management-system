# ADR-002 — FastAPI and SQLAlchemy

Status: Accepted

Reconstructed on 2026-11-27. Accepted on 2026-12-29. Owner: Tuấn.

## Context
Need a validated API between UI and relational database.

## Decision
Retain FastAPI, Pydantic and SQLAlchemy sessions; server checks all authorization.

## Alternatives considered
A monolithic UI/database app or another REST framework.

## Consequences / trade-offs
Team must maintain contracts and transactions, not rely on UI checks.

## Validation
UC-001/002/008 use Pydantic request models, FastAPI dependencies and SQLAlchemy sessions. The integrated OpenAPI document has 48 operations. TC-008-02 exercised ownership checks. See [RUN-008](../sdd/TEST_EXECUTION_LOG.md#run-008).

## Approval
Team consensus recorded by Khánh on 2026-12-29. [Approval source and scope](../sdd/REVIEW_LOG.md#approvals).
