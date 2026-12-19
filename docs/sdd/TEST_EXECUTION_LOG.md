# Test execution and evidence log

Status: PARTIAL / SPRINT 3 INTEGRATION BLOCKED. Historical RUN-001–003 are retained; RUN-004 remains NOT RUN. Sprint 3 regression (Khoa) and the latest main regression (RUN-006) failed because the admin and tournament routers are not mounted. RUN-005A–D record Hùng's earlier allocation evidence; the isolated PostgreSQL checks passed within their stated scope.

Environment / OS: see each run below. Repository commit SHA: `77782b0` (RUN-001/002). PostgreSQL version: 16.16 (RUN-003). Migration revision: `0002_complete` (RUN-003); RUN-001/002 use SQLite `create_all` fixtures. RUN-005A–D: commit `ae9caa6b2d74bb67b63ac27c2371a1fd1c6cf190`, PostgreSQL 16.2 for allocation checks. RUN-006: commit `b86d37bab5b2b1e21cf33b9cd7ee89052c1e9d8f` (SQLite). Runner/date: see each run.

| Run ID | TC IDs or suite | Actual result | Evidence link | Defect / notes |
|---|---|---|---|---|
| RUN-001 | Sprint 1 API regression (`backend/tests/test_sprint1.py`, 4 tests) | PASS | pytest output in section RUN-001 below | SQLite fixture, not PostgreSQL; TC-005-02 partial |
| RUN-002 | Sprint 2 API lifecycle (`backend/tests/test_sprint2_integration.py`, 2 tests) | PASS | pytest output in section RUN-002 below | SQLite fixture, not PostgreSQL; TC-011-03 partial |
| RUN-003 | PostgreSQL concurrency | PASS | Local evidence: D:\DatSan_QA_Evidence\ | 1 HTTP 201, 49 HTTP 409; 0 overlapping allocation pairs |
| RUN-004 | Browser Sprint 2 acceptance | NOT RUN | — | — |
| Sprint 3 regression (Khoa) | Added fullstack and knockout tests | FAIL | Khoa's regression section below | 7 passed, 3 failed; missing admin and tournament routers |
| RUN-005A | Sprint 1/2 regression on current main | PASS | 6 pytest tests passed; output below | SQLite fixtures; not Sprint 3 proof |
| RUN-005B | UC-014 route integration and TC-014-03 booking against a scheduled match fixture | PARTIAL / BLOCKED | Actual HTTP and SQL results below | Booking protection passes; tournament routes return 404 on main |
| RUN-005C | UC-014 allocation, lifecycle, fixtures and team conflict checks | PASS — isolated router only | PostgreSQL 16.2 probe results below | Not official main integration acceptance |
| RUN-005D | DB-05/06/07/08/09/10 PostgreSQL allocation invariants | PASS — exercised scenarios | SQLSTATE 23P01; invariant checks below | Local PostgreSQL; no Docker/browser acceptance |
| RUN-006 | Full regression on main after PR #33 | FAIL | RUN-006 below | 7 passed, 3 failed, 2 warnings |

## Gate decisions
Development gate: Pending. QA gate: Pending / Sprint 3 integrated acceptance blocked. Review and approvals: Pending. Isolated-router PostgreSQL results do not establish full integration acceptance.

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

## RUN-005A–D — Sprint 3 allocation verification (UC-014)

- **Owner:** Le Manh Hung (Database).
- **Execution:** AI-assisted automated local QA, requested by Hùng; no manual tester or reviewer sign-off is claimed.
- **Date:** 2026-12-19 (Asia/Ho_Chi_Minh).
- **Repository:** [akira-aswell/sports-booking-management-system](https://github.com/akira-aswell/sports-booking-management-system), branch `main`, [commit ae9caa6b2d74bb67b63ac27c2371a1fd1c6cf190](https://github.com/akira-aswell/sports-booking-management-system/commit/ae9caa6b2d74bb67b63ac27c2371a1fd1c6cf190). Git status was clean.
- **Scope:** BR-006, UC-014-AC-01–06 / TC-014-01–06, UC-007 allocation regression, RULE-017, DB-05–10, ADR-004. No new policy is approved by this run.
- **Environment:** isolated Linux x86_64, Python 3.12.16, FastAPI 0.141.1, httpx 0.28.1, SQLAlchemy 2.1.10, psycopg 3.3.10, Alembic 1.20.1, pytest 9.2.0. PostgreSQL 16.2, btree_gist 1.7; no Docker. Sprint 1/2 regression: SQLite fixtures. Sprint 3 allocation: disposable PostgreSQL database, Alembic revision `0002_complete`.
- **Fixture:** 3 valid courts, 30-minute buffer, opening hours 06:00–22:00, minimum duration 60 minutes, QA owner/player/organizer accounts, approved tournament teams. Future slot date 2026-12-26 UTC+7 (mixed concurrent request on 2026-12-27). All data created only in a disposable local database.
- **Result:** PARTIAL / INTEGRATION BLOCKED. The official main entrypoint still excludes the tournament router. No backend, migration, production database, Git branch, or remote source was edited.

### RUN-005A — Existing API regression

Observed pytest output (exit code 0; from checked-out main):

```text
collecting ... collected 6 items
tests/test_sprint1.py::test_health_and_registration_cannot_escalate_role PASSED [ 16%]
tests/test_sprint1.py::test_auth_and_admin_sport_access PASSED [ 33%]
tests/test_sprint1.py::test_owner_court_permissions_and_search PASSED [ 50%]
tests/test_sprint1.py::test_hour_validation_and_maintenance_slot PASSED [ 66%]
tests/test_sprint2_integration.py::test_UC007_UC008_UC010_UC011_booking_payment_notification PASSED [ 83%]
tests/test_sprint2_integration.py::test_UC009_reschedule_releases_original_slot PASSED [100%]
6 passed, 2 warnings in 2.81s
```

Warnings: pytest CallSpec2 alias deprecation (AnyIO plugin), Starlette TestClient httpx deprecation. No existing regression test failed. At this recorded revision (before PR #33), the only tracked test suites are `test_sprint1.py` and `test_sprint2_integration.py`; `test_fullstack.py` and `test_knockout.py` are not present. Thus the full Sprint 3 regression suite has not been run.

### RUN-005B — Official main: route availability and booking against match fixture

The official `app.main:app` was used unchanged. The health endpoint returned 200 (version 0.2.0). Both `GET /api/tournaments` and `POST /api/tournaments/1/matches/1/schedule` returned HTTP 404, with no tournament routes in OpenAPI. Booking-side results use a pre-seeded scheduled match and allocation; integrated match scheduling remains blocked.

| Scenario | Expected | Observed | Result |
|---|---|---|---|
| Main tournament list and scheduling endpoints | Routes available for Sprint 3 | Both HTTP 404; OpenAPI has no tournament routes | BLOCKED / integration gap |
| TC-014-03: booking on Court 1, 10:00–11:00 against existing match 10:00–11:00 | 409, no new booking/payment/allocation/notification | 409; counts remained [0, 0, 1, 0] | PASS for booking-side fixture; integrated AC PARTIAL |
| Buffer-only conflict 11:00–12:00 against match allocation 10:00–11:30 | 409 | 409 | PASS |
| Adjacent slot 11:30–12:30 | 201 | 201 | PASS |
| Booking amount excludes 30-minute buffer | 200000.00; allocation end = business end + 30 minutes | 200000.00; delta 1800 seconds | PASS |
| Duplicate booking on occupied slot | 409 | 409 | PASS |
| Cancel booking then rebook released interval | 200; allocation inactive; 201 | 200; active=false; 201 | PASS |

### RUN-005C — Isolated tournament router on real migrated PostgreSQL

Results are from an isolated FastAPI TestClient application with the existing tournament router and real PostgreSQL. Official main was unchanged; registration and approval workflow acceptance was not covered.

| TC / scenario | Expected | Observed | Result at test scope |
|---|---|---|---|
| TC-014-01: generate round robin with 4 approved teams | 6 matches | HTTP 200, 6 | PASS (isolated) |
| TC-014-02: generate knockout with 4 approved teams | 2 first-round matches | HTTP 200, 2 | PASS (isolated) |
| Booking 15:00–16:00 first; schedule match on same court/time | Booking 201, match 409 | 201; 409; match remained PLANNED with no allocation | PASS (isolated) |
| TC-014-03: schedule match 17:00–18:00; create overlapping booking | Match 200; booking 409 | 200; 409 | PASS (isolated) |
| Match–match overlap on same court | 409 | 409 | PASS (isolated) |
| TC-014-05: same team overlapping on another court, same tournament | 409 | 409 | PASS (isolated) |
| TC-014-04: wrong sport; interval outside tournament dates | 422 for each | 422; 422 | PASS (isolated) |
| Different court AND disjoint teams at same time | 200 | 200 | PASS (isolated) |
| Reschedule match to occupied booking slot | 409 and original allocation unchanged | 409; preserved match and allocation ID 5, Court 1, 17:00–18:30 incl. buffer | PASS (isolated) |
| Reschedule match to 19:00; use old slot | 200, same allocation ID; old slot booking 201 | 200; ID 5 preserved; 201 | PASS (isolated) |
| Cancel tournament and reuse match slot | 200, both allocations inactive, new booking 201 | 200; false/false; 201 | PASS (isolated) |
| TC-014-06: knockout with odd approved team count (3) | 422 | 422 | PASS (isolated) |
| Concurrent booking vs match on Court 2, 2026-12-27 10:00–11:00 (2 workers) | One success, one 409; one active allocation | Booking 201; match 409; SQL count 1 | PASS (isolated; two-request race per run) |

**Traceability disposition:** TC-014-03 is PARTIAL for official main (booking-side fixture confirmed); all six TC-014 assertions have supporting isolated-router evidence, but full integrated acceptance remains BLOCKED until router integration and a rerun. Integrated TC-014-01–06 acceptance is not PASS. Cross-tournament team conflicts and unresolved OD-02/03/04/05 policy changes are not claimed.

### RUN-005D — PostgreSQL schema and integrity evidence

Both migrations applied successfully, revision `0002_complete` (head). The btree_gist extension is installed and the active-only half-open-range exclusion constraint exists.

```text
server_version [('16.2',)]
migration [('0002_complete',)]
extension [('btree_gist', '1.7')]
exclusion [('no_active_allocation_overlap', "EXCLUDE USING gist (court_id WITH =, tstzrange(start_at, end_at, '[)'::text) WITH &&) WHERE (active)")]
```

Direct database conflict results: PostgreSQL rejected both a second overlapping match allocation and an overlapping booking allocation (without relying on the application precheck). Both failed transactions were rolled back; the new match and booking rows did not persist.

```text
DIRECT match-match SQLSTATE 23P01 constraint no_active_allocation_overlap
DIRECT failed transaction did not persist new match: PASS
DIRECT match-booking SQLSTATE 23P01 constraint no_active_allocation_overlap
DIRECT failed transaction did not persist new booking: PASS
ISOLATED concurrent booking-match: [('booking', 201), ('match', 409)]
SQL overlapping_pairs: PASS (0)
SQL invalid_source_period: PASS (0)
SQL booking_court_mismatch: PASS (0)
SQL match_court_mismatch: PASS (0)
SQL active_cancelled_booking: PASS (0)
SQL missing_payment_or_allocation: PASS (0)
SQL active_cancelled_tournament: PASS (0)
SQL allocation totals [(9, 6, 6, 3)]
SQL concurrency-slot active count 1
ALL PROBE ASSERTIONS PASSED (main missing router still blocks integrated Sprint 3)
```

Allocation totals: 9 total, 6 active, 6 booking-source and 3 match-source. Both runs exited with code 0 and returned the same conflict outcomes. Zero overlapping active allocation pairs were observed. Results cover the exercised scenarios only.

### Outstanding results

| Item | Status | Observation |
|---|---|---|
| Integrated Sprint 3 acceptance | BLOCKED | Tournament router is not mounted in `backend/app/main.py`; HTTP 404 on main |
| Full Sprint 3 regression | NOT RUN in RUN-005 | Fullstack and knockout suites unavailable on ae9caa6; later executed in RUN-006 |
| Docker Compose and browser end-to-end | NOT RUN | Local API and database evidence only |
| 50-worker concurrency | NOT RUN in RUN-005 | Historical RUN-003 retained; RUN-005 mixed races used 2 workers each |
| Cross-tournament conflict and unresolved scheduling policies | NOT RUN | Outside this run's approved scope |
| Team review and acceptance | PENDING | No reviewer sign-off recorded |

## RUN-006 — Regression on updated main after PR #33

- **Date:** 2026-12-19 (Asia/Ho_Chi_Minh).
- **Commit:** `b86d37bab5b2b1e21cf33b9cd7ee89052c1e9d8f` (main, merge PR #33 from test/s3-regression).
- **Execution:** AI-assisted automated recheck for Hùng; no reviewer approval claimed.
- **Environment:** Linux, Python 3.12.16, pytest 9.2.0, existing SQLite test fixture.
- **Result:** FAIL — 7 passed, 3 failed, 2 warnings in 4.50 s; exit code 1.

| Failed test | Expected | Observed |
|---|---|---|
| test_fullstack.py::test_permissions_admin_and_maintenance (line 60) | 403 for unauthorized admin overview | 404 |
| test_fullstack.py::test_tournament_registration_fixture_scores_and_slot_conflict (line 76) | 201 for tournament creation | 404 |
| test_knockout.py::test_knockout_creates_final_and_completes (line 17) | 201 for tournament creation | 404 |

Main still omits the admin and tournament routers. Results match Khoa's findings. All six existing regression tests and the new booking workflow test passed. The remaining assertions in the three failed tests were not reached. Two non-fatal deprecation warnings concerned AnyIO's pytest CallSpec2 alias and Starlette's TestClient httpx use.

PostgreSQL was not rerun on this revision. The RUN-005 PostgreSQL evidence remains tied to ae9caa6, not b86d37b. The code diff between these two revisions adds test_fullstack.py and test_knockout.py and updates this log and the traceability matrix; no backend application or migration code changed. Full Sprint 3 integration remains blocked.
