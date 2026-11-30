# Test execution and evidence log

Status: NOT RUN. Fill only after execution in the actual team environment.

Environment / OS: Pending. Repository commit SHA: Pending. PostgreSQL version: Pending. Migration revision: Pending. Runner/date: Pending.

| Run ID | TC IDs or suite | Actual result | Evidence link | Defect / notes |
|---|---|---|---|---|
| RUN-001 | Sprint 1 API regression | NOT RUN | — | — |
| RUN-002 | Sprint 2 API lifecycle | NOT RUN | — | — |
| RUN-003 | PostgreSQL concurrency | PASS | Local evidence: D:\DatSan_QA_Evidence\ | 1 HTTP 201, 49 HTTP 409; 0 overlapping allocation pairs |
| RUN-004 | Browser Sprint 2 acceptance | NOT RUN | — | — |
| RUN-005 | Sprint 3 regression | NOT RUN | — | planned |

## Gate decisions
Development gate: Pending. QA gate: Pending. Known risks and approvals: Pending. Update the relevant TC rows in traceability after verification; retain logs of failures as well as successes.

## RUN-003 — PostgreSQL Concurrency Verification

- **Tester:** Le Manh Hung
- **Date:** 2026-11-30
- **Test case:** TC-007-03
- **Environment:** Docker Compose, PostgreSQL 16.16
- **Migration:** `0002_complete`
- **Scenario:** 50 concurrent requests, Court 1, 2026-12-04 18:00–19:00 (UTC+7)
- **HTTP results:** 1 × 201, 49 × 409
- **Booking ID:** 9
- **Active allocations:** 1
- **Overlapping allocation pairs:** 0
- **Result:** PASS
- **Evidence:** `D:\Hung Le\Subject\SE\DatSan_QA_Evidence\`