# Test execution and evidence log

Status: PARTIAL. RUN-001, RUN-002 (SQLite fixture) and RUN-003 (PostgreSQL) executed; RUN-004 and RUN-005 not run. Fill only after execution in the actual team environment.

Environment / OS: see each run below. Repository commit SHA: `77782b0` (RUN-001/002). PostgreSQL version: 16.16 (RUN-003). Migration revision: `0002_complete` (RUN-003); RUN-001/002 use SQLite `create_all` fixtures. Runner/date: see each run.

| Run ID | TC IDs or suite | Actual result | Evidence link | Defect / notes |
|---|---|---|---|---|
| RUN-001 | Sprint 1 API regression (`backend/tests/test_sprint1.py`, 4 tests) | PASS | pytest output in section RUN-001 below | SQLite fixture, not PostgreSQL; TC-005-02 partial |
| RUN-002 | Sprint 2 API lifecycle (`backend/tests/test_sprint2_integration.py`, 2 tests) | PASS | pytest output in section RUN-002 below | SQLite fixture, not PostgreSQL; TC-011-03 partial |
| RUN-003 | PostgreSQL concurrency | PASS | Local evidence: D:\DatSan_QA_Evidence\ | 1 HTTP 201, 49 HTTP 409; 0 overlapping allocation pairs |
| RUN-004 | Browser Sprint 2 acceptance | NOT RUN | — | — |
| RUN-005 | Sprint 3 regression | NOT RUN | — | planned |

## Gate decisions
Development gate: Pending. QA gate: Pending. Known risks and approvals: Pending. Update the relevant TC rows in traceability after verification; retain logs of failures as well as successes.

## RUN-001 / RUN-002 — Backend API regression (pytest)

- **Tester:** Dang Viet Khoa
- **Date:** 2026-12-01
- **Commit:** `77782b0` (main after PR #25)
- **Environment:** Windows 11, Python 3.12.0, pytest 9.2.0, `backend/.venv` from `requirements-dev.txt`
- **Database:** SQLite fixture from `backend/tests/conftest.py` (not PostgreSQL; no Docker)
- **Command:** `cd backend; .\.venv\Scripts\python.exe -m pytest -v`
- **Result:** 6 passed, 1 warning (StarletteDeprecationWarning about `httpx` in `starlette.testclient`; does not affect results)

```
tests/test_sprint1.py::test_health_and_registration_cannot_escalate_role PASSED
tests/test_sprint1.py::test_auth_and_admin_sport_access PASSED
tests/test_sprint1.py::test_owner_court_permissions_and_search PASSED
tests/test_sprint1.py::test_hour_validation_and_maintenance_slot PASSED
tests/test_sprint2_integration.py::test_UC007_UC008_UC010_UC011_booking_payment_notification PASSED
tests/test_sprint2_integration.py::test_UC009_reschedule_releases_original_slot PASSED
```

TC marked PASS in traceability from these runs (only where the test asserts the expected result):

- RUN-001: TC-001-01/02/03, TC-002-01/02/03, TC-003-01/02, TC-004-01/02/03, TC-005-01/02/03, TC-006-01, TC-016-01/02 (17).
- RUN-002: TC-007-01/02, TC-008-01/02, TC-009-01/02, TC-010-01/02, TC-011-01/02/03 (11).
- Partial: TC-005-02 (200 twice asserted; no duplicate weekday not asserted directly), TC-011-03 (404 asserted; no mutation not asserted separately).
- Not covered by these runs, remain NOT RUN: TC-001-04, TC-002-04, TC-003-03/04, TC-004-04, TC-005-04/05, TC-006-02/03/04, TC-007-04/05/06, TC-008-03/04/05, TC-009-03/04/05, TC-010-03/04, TC-011-04, TC-016-03, and all Sprint 3 TC.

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

## Sprint 3 regression — 2026-12-19 (Khoa, scheduled 2026-12-18)

Base akira-aswell/main at ae9caa6, local branch test/s3-regression. Added test_fullstack.py and test_knockout.py from lehung20306/sports-booking-management-system at 00b9406 under backend/tests. Existing suites retained.

From backend on Windows, run `.\.venv\Scripts\python.exe -m pytest -q -ra --tb=short` with the in-memory SQLite fixture. **FAIL** — 7 passed, 3 failed, 1 Starlette deprecation warning in 5.16 s. All six existing tests and the new booking flow passed.

| Failed assertion | Request | Expected | Observed |
| --- | --- | --- | --- |
| test_fullstack.py line 60 | GET /api/admin/overview as player | 403 | 404 |
| test_fullstack.py line 76 | POST /api/tournaments | 201 | 404 |
| test_knockout.py line 17 | POST /api/tournaments | 201 | 404 |

Backend integration issue for Tuấn — app/main.py omits admin and tournaments (including teams). Later assertions in the three affected tests were not reached. Registering both routers under /api in memory before pytest.main produced 10 passed, 2 warnings in 5.21 s for diagnosis only. Rerun the standard command after integration before marking these cases passed. No PostgreSQL, browser or CI run in this session.
