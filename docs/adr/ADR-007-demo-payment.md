# ADR-007 — Simulated payment instead of real gateway

Status: Accepted

Reconstructed on 2026-11-27. Accepted on 2026-12-29. Owner: Vũ / Tuấn.

## Context
Course project needs payment workflow demonstration without financial integration.

## Decision
Separate Payment state; user submits reference, owner verifies demo marker, cancellation may flag manual refund review.

## Alternatives considered
Real gateway and webhooks; no payment feature.

## Consequences / trade-offs
Never represent PAID as confirmed bank receipt; no automatic transfer/refund.

## Validation
The [booking API](../../backend/app/api/bookings.py) and [Admin overview](../../backend/app/api/admin.py) keep payment markers separate. TC-009-02 and TC-010-01/02 verify SUBMITTED, PAID and REFUND_REVIEW in the local demo. See [RUN-008](../sdd/TEST_EXECUTION_LOG.md#run-008).

## Approval
Team consensus recorded by Khánh on 2026-12-29. [Approval source and scope](../sdd/REVIEW_LOG.md#approvals).
