# Test execution and evidence log

**Current status.** The [22 December regression](#run-007) passed after the Sprint 3 router integration. RUN-006 documents the earlier failure on `b86d37b`. The team roster response and the constraint inventory query still need review. RUN-004 remains NOT RUN.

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
| RUN-007 | Integrated Sprint 1–3 regression, A11–A17 and PostgreSQL checks | PASS within the tested scope | [22 December evidence](#run-007) | Stale member response and constraint lookup need review |

## Gate decisions
Development and QA decisions remain pending. RUN-007 supersedes the router blocker observed in RUN-005 and RUN-006. No reviewer approval is recorded here.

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

## RUN-007

**Sprint 3 integrated regression, 22 December 2026, Asia/Ho_Chi_Minh.** Khoa owns this QA run. Automated tests used a clean export of [37b2bca](https://github.com/akira-aswell/sports-booking-management-system/commit/37b2bcaf5dfbcd31c4242b44f010f715a66f57a6) after [PR #36](https://github.com/akira-aswell/sports-booking-management-system/pull/36). The application registered both routers without test overrides. The three failures from RUN-006 did not recur. Approval is pending.

### Environments and scope

- On Windows with Python 3.12.0, `python -m pytest -q --tb=no -rA` ran the four backend test files against SQLite. The 4 Sprint 1, 2 Sprint 2, 3 fullstack and 1 knockout tests passed in 23.56 s. The one warning was a Starlette TestClient deprecation.
- [CI run 6](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/50966503667) checked out the same SHA. The backend passed 10 tests in 4.21 s and migrated SQLite through `0002_complete`. TypeScript and Vite passed on Node 22. The local build used Node 20.17.0 and Vite 5.4.21.
- Playwright 1.58.2 drove headless Chromium 159.0.8154.6 against the built React UI. Uvicorn served FastAPI and the static assets on loopback. The integration database ran in an isolated PostgreSQL 16.16 container with demo seed and disposable accounts. This setup bypassed the Compose gateway.
- A11–A17 below mix browser actions with direct HTTP and SQL assertions where the UI cannot demonstrate the result. The [matrix](../../specs/TRACEABILITY_MATRIX.md) records the observed result for each of 76 catalog cases. These are distinct from the 10 pytest functions. Supplemental probes ran outside the checked-in suite. RUN-004 remains unexecuted.

### Browser acceptance

| Check | Actor and action | Observed | Result |
| --- | --- | --- | --- |
| A11 | Captain created QA Atlas and added QA Linh | POST team 201, POST member 200. GET and the team card displayed one member after the UI fetched the roster again. See the response issue below. | PASS |
| A12 | Organizer created round-robin and knockout events. Captain registered four teams in each. | Each event returned 201 and OPEN. Both pages showed four pending registrations. | PASS |
| A13 | Organizer approved each team and generated fixtures | Four approvals per event. Six round-robin matches and two knockout semifinals appeared. | PASS |
| A14 | Organizer assigned the first round-robin match to court 10 at 08:00 on 30 December, UTC+07 | Match scheduled. Availability showed the slot occupied. Booking over it, scheduling over an existing booking, and scheduling a second match on the same court returned 409. A simultaneous match for the same team on court 5 also returned 409. | PASS |
| A15 | Organizer entered 3–1, 1–0 and 1–1 | UI and API agreed on points and goal difference. Atlas led Comet with 4 points each and differences of +2 and +1. Additional score edits via API tested the remaining tie-breaks. | PASS |
| A16 | Organizer scheduled both semifinals and the final | A 2–0 and a 0–3 result advanced the two winning teams to match 15. Its 2–1 result displayed the finished state and the API returned COMPLETED. | PASS |
| A17 | Admin opened the dashboard and locked a disposable player | The dashboard count matched 12 users. The player session worked before locking. The existing session and a fresh login both returned 401 afterward. | PASS |

### PostgreSQL and API evidence

The database migrated from empty through `0001_initial` to `0002_complete`. The catalog contained `btree_gist` and `no_active_allocation_overlap`. The 50-worker test ran on a fresh slot before creating additional fixtures. Reproduction requires a free future slot on a disposable demo database.

```text
python scripts/verify_pg_concurrency.py --base http://127.0.0.1:<local-port>/api --court 10 --workers 50 --date 2026-12-30
HTTP counts: {201: 1, 409: 49} Booking IDs: [9]
```

SQL counted one active allocation for booking 9 on court 10 from 18:00 to 19:00 UTC+07. It remained active after the overlapping maintenance request returned 409. The [database verification queries](DB_VERIFICATION.sql) returned zero rows in all six exception checks, including active overlaps, invalid source or period, court mismatches, allocations for rejected or cancelled bookings, and bookings missing payment or allocation. Cancelling tournament 3 released all three scheduled slots. SQL found zero active allocations for its matches.

| Catalog area | Additional observations on this revision |
| --- | --- |
| TC-001–004 and TC-016 | Registration rejected a privileged role and duplicate email without creating extra users. Inactive courts and sports disappeared from search. Creating a court with an inactive sport returned 422 and did not increase the owner's court count. |
| TC-005–007 | Two replacements each returned seven unique weekdays. Conflicting closing hours returned 409 and preserved the schedule. Invalid time requests returned 422. Maintenance and outside-hours requests returned 409. The new player's list stayed empty. Ninety minutes at 200000 per hour cost 300000.00. |
| TC-008–011 | Rejection freed the slot. Moving a booking to a taken slot or moving after submission or payment returned 409 and preserved the original reservation. A confirmed fixture starting 15 minutes before the check could not be cancelled. A foreign notification update returned 404 and the read flag stayed false. |
| TC-012–014 | Changing only the case of a member name returned 409. Member 41 returned 409 with 40 retained. An unrelated organizer received 403. Capacity and closed registration both returned 409. An invalid knockout field of three approved teams returned 422 with zero matches. |
| TC-015 | A tied knockout score returned 422. Editing a semifinal after the final existed returned 409. With equal points and goal difference, Comet ranked above Atlas on goals scored (2 vs 1). With both at 2 goals, Atlas ranked first by name. |
| TC-017 | Anonymous, player and admin overview requests returned 401, 403 and 200. An attempted admin self-lock returned 409. |

### Review notes

- **Team response.** On an empty team the member POST returned a list of length 0. An immediate GET returned length 1. A11 checks what the captain sees, and TC-012-01 checks the two response codes. Both passed. The POST representation remains stale. Tuấn should review it before consumers rely on the returned roster.
- **Constraint inventory.** The exact-name query in `DB_VERIFICATION.sql` found only the exclusion constraint. A separate `pg_constraint` lookup by table and type found four check constraints with prefixed names, including `ck_court_allocations_ck_allocation_single_source`. Hùng should verify the name filter. No migration was edited.
- Khánh and the feature owners still need to decide the QA gate. This execution records evidence and does not grant approval.
