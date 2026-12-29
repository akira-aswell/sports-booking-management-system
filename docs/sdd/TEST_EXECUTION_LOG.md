# Test execution and evidence log

**Current evidence.** [RUN-009](#run-009) covers the refinement. [RUN-008](#run-008) covers the integrated demo and repeats the affected scenarios after fixes. Earlier entries describe their original dates and revisions. RUN-004 remains NOT RUN for its historical Sprint 2 candidate.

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
| RUN-007 | Integrated Sprint 1–3 regression, A11–A17 and PostgreSQL checks | PASS within the tested scope | [22 December evidence](#run-007) | Stale member response and constraint lookup needed review |
| RUN-008 | Integrated demo, 76 TC expectations, A01–A18 and database checks | PASS after corrections | [29 December evidence](#run-008) | [Issue dispositions](../TEST_RESULTS.md#known-issues) |
| RUN-009 | Post-PR #42 regression, 14 new cases and A01–A18 | PASS locally after fixes | [Refinement evidence](#run-009) | CI and merge tracked separately |

## Gate decisions
See the [approval source and release decision](REVIEW_LOG.md#approvals). RUN-007 superseded the router blocker in RUN-005 and RUN-006. RUN-008 verifies the subsequent corrections.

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

## RUN-008

29 December 2026, UTC+07, Windows. Codex executed these checks on behalf of Khánh. [Review source](REVIEW_LOG.md#approvals) · [Per-case observations](../../specs/TRACEABILITY_MATRIX.md) · [Test catalog](TEST_CASES.md).

### Revisions and procedure

| Revision on `fix/sprint3-finalization` | Scope and observed result |
|---|---|
| `9af14f8b62078c8398aad638cb8e3f457c59b4fa` plus new acceptance tests | **FAIL** in three of five tests. An empty roster came back after member creation, 90 minutes plus one second returned 201, and a valid match received 422 after SQLite discarded the timezone. With UTC normalization the next assertion exposed a null court name. |
| `d9e43f2ad291d85bb4b63d8d88a75b4db308cbbd` | Backend fixes and SQL inventory. 15 pytest tests passed. Clean Compose startup exposed a transient Nginx 502 before Uvicorn was ready. Chrome rejected 150000 and 200000 as step mismatches, blocking A09. |
| `ca1f0106cb411528704b80d48d16b98a481deb72` | Added backend readiness and corrected the price input. Fresh local clone, isolated images and empty volume. Compose waited for a healthy backend before starting Nginx. First proxied health check returned ok. Chrome accepted 150000, 200000 and 200000.50 and rejected 0 and −1. A11–A17 passed. A04 **failed** because a second player received 409 without a visible error. |
| `c1fc9ecc872cd18ee7138b396b0fe691235ffb24` | Rebuilt the frontend from a clean clone with `docker compose up --build -d --no-deps frontend`. The backend, migrations and Compose configuration were unchanged from ca1f010. Repeated both browser groups successfully through Nginx. |

- In the ca1f010 clone, Windows Python 3.14.3 with pytest 9.2.0 ran `python -m pytest -q -p no:cacheprovider --tb=short` from backend. **15 passed in 25.61 s**, exit 0. One Starlette TestClient/httpx deprecation warning. `alembic upgrade head` and `alembic current` reached `0002_complete` on a fresh SQLite file.
- Docker Engine 29.9.3 and Compose v5.7.1 ran `docker compose up --build -d --wait --wait-timeout 180` with the example environment, isolated project and named volume `datsan-release-20261229`, QA image tags and DB host port 15433. The TypeScript and Vite 5.4.21 build passed on Node 22. Python 3.12.16 served 48 operations on 42 OpenAPI paths at port 8000. Nginx 1.27.5 served the UI and proxied /api at port 5173. The seed created 7 users, 6 sports, 12 courts, 8 bookings, 6 teams, 2 tournaments and 6 matches.
- Playwright 1.66.1 drove headless Chrome 159.0.8154.113 with separate role sessions. Temporary runners used the [A01–A18 checklist](../DEMO_AND_QA.md#3-manual-end-to-end-acceptance-checklist), supplemental HTTP requests and SQL. The repository includes [five new regression tests](../../backend/tests/test_acceptance.py). Browser and live API probes ran outside pytest. A missed detail link, a navigation during the frontend rebuild and reading a response after reload interrupted early probes. Repeating the affected groups with the correct link, a running gateway and response capture before navigation exited 0.

### Browser observations

| Checks | Observed on c1fc9ec | Result |
|---|---|---|
| A01–A02, A09–A10 | Owner created court 17, changed opening to 07:00 and added maintenance 5. The visitor filtered by name, sport, district and price. On 15 Jan 2027, 09:00 was disabled and 18:00 available. Later maintenance over the booking and closing at 17:00 returned 409. | PASS |
| A03–A04 | Two players selected 18:00–19:00 before either submitted. Booking 18 returned 201, PENDING and UNPAID. The other player saw the 409 alert. After refresh the slot was disabled and the stale checkout had disappeared. | PASS |
| A05–A08, A18 | Owner approval, reference submission and confirmation produced CONFIRMED, SUBMITTED and PAID. Cancellation produced CANCELLED and REFUND_REVIEW. The slot reopened. Notification 75 stayed read after reload and SQL confirmed its flag. | PASS |
| A11–A13 | Team 11 returned 201 and its member POST returned 200 including member 32. GET and the card matched. Four pending entries were approved per event. Tournament 7 produced matches 22–27 and tournament 8 produced semifinals 28–29. | PASS |
| A14–A15 | Match 22 on court 1 at 08:00 on 25 Jan 2027 blocked a booking and a second match. A shared team on court 10 also received 409. Scores 3–1, 1–0 and 1–1 yielded points 4/4/0/0 and differences +2/+1/−1/−2. API edits put Comet above Atlas on goals scored and Atlas first by name when otherwise tied. | PASS |
| A16–A17 | Semifinal scores 2–0 and 0–3 advanced the winners to match 30. The 2–1 final completed tournament 8. Admin saw 11 accounts and locked disposable account 11. Its existing session and a fresh login both returned 401. | PASS |

Additional checks found a login redirect for guests, PLAYER/OWNER only in registration and denials for a player visiting Admin and Organizer. Search, detail and bookings had document widths equal to the 390, 768 and 1440 px viewports. This was a width check only.

### PostgreSQL evidence

PostgreSQL 16.16 migrated through `0002_complete` on the new volume. The [read-only verification script](DB_VERIFICATION.sql) ran with `psql -v ON_ERROR_STOP=1`. It found `btree_gist`, four validated CHECKs (both periods, nonnegative amount and single source), and the validated GiST exclusion `no_active_allocation_overlap` on court and active half-open timestamp ranges. Each of the six exception queries returned zero rows after browser and API activity.

TC-007-03 used a previously free court with a 60-minute slot. The harness invoked the unchanged script with a local timing wrapper around HTTP calls. Both the direct API and the independent SQL check targeted the same QA project.

```text
python scripts/verify_pg_concurrency.py --base http://127.0.0.1:8000/api --court 1 --workers 50 --date 2027-01-20
HTTP counts: {201: 1, 409: 49} Booking IDs: [9]
POST response headers, ms: min 712.4 p50 1837.7 p95 2334.6 max 2355.3
```

Exit 0. For 18:00–19:00 UTC+07 on 20 Jan 2027, SQL found exactly one active allocation, booking 9, 11:00–12:00 UTC on court 1. The global count of overlapping active pairs was zero. The player then cancelled booking 9 by API and the final SQL inventory showed it inactive. Latencies cover time to response headers. No latency SLA applies.

For tournament 6, two simultaneous same-team scheduling requests on courts 1 and 5 returned 409 and 200. Match 18 moved from court 5 to 1. POST and GET agreed on its new court. A booking on court 5 then blocked a move back with 409 and preserved the match. Cancelling tournaments 3 and 6 left zero active match allocations out of three and one respectively. The SQLite suite also checked that different tournaments can use the same team simultaneously on distinct courts.

The [matrix](../../specs/TRACEABILITY_MATRIX.md) records the individual assertions, including TC-009-04 with a simulated clock. An automated consistency check matched seven BRs, 17 UC links, 76 distinct AC and TC IDs, all Given/When/Then fields against test setup/action/expected, code paths and the Markdown/CSV rows. The 76 catalog cases combine evidence across methods. They are separate from the count of pytest functions.

### Post-merge verification

29 December 2026, UTC+07. [PR #41](https://github.com/akira-aswell/sports-booking-management-system/pull/41) merged `79a9f2414b510844e18518579180ad8804d43a96` into [main at f0d9976](https://github.com/akira-aswell/sports-booking-management-system/commit/f0d997643fe6c6866eb45ff13f26caca92bc994d). The PR and merged trees were identical. A separate comparison with `c1fc9ec` showed no changes to backend, frontend or compose.yaml.

| Environment | Result | Evidence |
|---|---|---|
| [PR CI #13](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/52450460651) | PASS | Backend pytest and SQLite Alembic upgrade succeeded. Frontend TypeScript and Vite build succeeded. |
| [Main CI #14](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/52450578301) | PASS | Both jobs repeated successfully on `f0d997643fe6c6866eb45ff13f26caca92bc994d`. |
| Local checkout of the merged revision | PASS | `python -m pytest -p no:cacheprovider -q --tb=short` returned 15 passed in 20.09 s with one Starlette warning. The 76 mappings, test expectations, code paths and CSV agreed. |
| Running QA stack with identical application files | PASS | The Nginx health request returned ok. Alembic reported `0002_complete` at head. SQL found zero overlapping active allocations. |

The earlier A01–A18 and 50-worker results above remain tied to their tested revisions. The post-merge check reused the running QA stack. See the [Final Acceptance decision](REVIEW_LOG.md#acceptance).

<a id="run-009"></a>
## RUN-009

**29 December 2026, UTC+07. Local gate PASS after corrections.** Baseline `784dcf4c8411deecfc49836d0da56e466e125bf3` passed 15 pytest tests and a fresh invocation of npm run build in the Node 22 build image. The latest application tested was [775a1ecbf98b34935e3ae05a816b603cd53bd796](https://github.com/akira-aswell/sports-booking-management-system/commit/775a1ecbf98b34935e3ae05a816b603cd53bd796). Changes to documentation after this revision are recorded separately. The original 76 matrix results retain their run IDs. This run adds 14 pairs and repeats the automated suite and A01–A18. It does not claim 90 separate pytest tests.

### Environment and commands

Windows PowerShell, Python 3.14.3 on the host, Playwright 1.66.1 and headless Chrome 159.0.8154.113. Compose v5.7.1 used project `datsan-qa009`, an isolated override with QA-only image tags, volume `datsan-qa009-pg-20261229` and DB `datsan_qa009`. Loopback ports 15439 for PostgreSQL 16.16, 18009 for Python 3.12.16 and 15179 for Nginx 1.27.5. No user DB or existing .env was used for QA. Commands below omit the private local override path and connection settings.

| Check | Expected | Observed |
|---|---|---|
| Backend · `python -m pytest -q -p no:cacheprovider` from backend | Existing and new tests pass | PASS 25/25 in 58.11s. Starlette TestClient deprecation warning. The former OD-08 test checks the new lock then reactivates before its original off-grid and fee assertions. |
| `python -m alembic upgrade head` and `current` against isolated SQLite | Two upgrades to head | PASS 0002_complete |
| Compose `up -d --build --wait` and frontend `npm run build` | TypeScript, Vite, fresh migration, seed, healthy API before Nginx | PASS. Fresh volume created on the first build. Frontend rebuilt for layout corrections. No npm lint or test script defined. Direct health, Swagger, proxied health, root and /owner/bookings returned 200. Nginx config valid, no 502 observed. OpenAPI exposed 51 operations on 44 paths. |
| PostgreSQL `alembic current`, `pg_isready`, repeat `python -m app.seed` | Head, ready, no duplicate rows | PASS. Before and after repeated seed, counts were 7 users, 6 sports, 12 courts, 8 bookings, 8 payments, 11 allocations, 6 teams, 2 tournaments and 6 matches. |
| `psql -X -v ON_ERROR_STOP=1` with [SQL](DB_VERIFICATION.sql) | Extension and constraints present, no invariant violations | PASS 0002_complete, btree_gist, four validated CHECKs and no_active_allocation_overlap. Six exception queries empty after the browser and concurrency runs. A payment discrepancy inside an uncommitted QA transaction caused psql exit 3. Disconnect rolled it back and mismatch count returned to zero. |
| `python -m pytest -q backend/integration/postgres.py` with QA DATABASE_URL | Live PostgreSQL FK, CHECK and exclusion probes | PASS 8/8. Sport RESTRICT references from courts and tournaments only. SQLSTATE 23503, 23514 and 23P01. Booking–booking, both booking–match orders and match–match blocked. Inactive overlap allowed in savepoints. |

**TC-007-03.** On `775a1ec`, ran `python scripts/verify_pg_concurrency.py --base http://127.0.0.1:18009/api --court 1 --workers 50 --date 2027-02-13`. Availability checked the free interval 18:00–19:00 UTC+07. Expected and observed one HTTP 201 and 49 HTTP 409. Independent SQL counted one active allocation (booking 24) at those exact endpoints and zero active overlap pairs across all courts. Wall time 2.925 seconds including setup. The earlier 12 February slot on `abea513` gave the same distribution for booking 9 in 3.179 seconds. QA fixtures stay in the separate volume.

### Browser and API evidence

Playwright used separate role contexts through Nginx. Temporary runners outside the tracked tree exercised the [checklist](../DEMO_AND_QA.md#refinement) with HTTP checks for denied operations and SQL checks for persistence. The following observations are from the repeat on `775a1ec`.

| Expected scenarios | Observed result |
|---|---|
| A01–A04, A09–A10 · discovery, available and occupied slots, conflicts and owner edits | PASS. Court 15 opened at 07:00 on 4 February 2027. Maintenance 2 disabled 09:00. Visitor filters found only that court. Two players chose 18:00. Order 17 returned 201 PENDING/UNPAID, second checkout showed 409 and cleared. Conflicting maintenance and hours returned 409. |
| A05–A08, A18 · approval, simulated payment, release and private notification | PASS. Both clipboards read CL-HD-LEQUANGNAM-0017. Confirmation produced SUBMITTED then PAID. Player cancellation produced CANCELLED/REFUND_REVIEW. Rebooking the released slot succeeded. Owner dismissed then confirmed rejection of 18. SQL found both allocations inactive. Notification 45 stayed read on reload and badge fell from 14 to 13. Other owner and player received 403. |
| A11–A13 · roster, tournament registration and draw | PASS. Team 11 received member 32 in POST, GET and UI. Four teams registered and were approved for each event. Tournament 5 produced fixtures 16–21. Tournament 6 produced semifinals 22–23. |
| A14–A16 · conflicts, standings and knockout | PASS. Court 1 on 10 February 2027 held booking 19 and match 16 in adjacent slots. Booking over match, match over booking, match over match and same team on court 5 returned 409. Scores 3–1, 1–0 and 1–1 gave points 4/4/0/0 and differences +2/+1/−1/−2 in UI and API. Semifinal winners advanced to match 24. Its 2–1 score closed the knockout. |
| A17 and UC-016 · account and catalog | PASS. Dashboard matched 9 users. Admin locked disposable user 9. Existing session and new login returned 401. Deleted unused sport 10 after confirmation. Created sport 12 inline and verified auto-selection on court 16. Duplicate and referenced deletion gave 409. |
| Revised OD-08 · no bypass | PASS. Locked sport 12 disappeared from discovery. Court 16 showed suspension without checkout. Stale UI and direct API returned 409, order 20 stayed intact. Order 21 succeeded after unlock. Pytest also checked absence of side effects on all four tables. |
| UC-008–011 · queues, actions and badge | PASS. Checked all tabs and sort directions. API test used 206 orders. Browser clock advanced past a start and hid cancellation for both roles while leaving unpaid player rescheduling available. New account had no old badge. Focus, read and 30s polling updated the count. Instrumentation observed one interval then zero on logout. UI-only fixture 101 showed 99+ on desktop and mobile. API test independently counted 102 events beyond the list cap. |
| NFR-06 · responsive and developer text | PASS. Nine pages at 360×800, 390×844, 768×1024, 1366×768 and 1920×1080. Search, detail, owner form and queues, notifications, admin, organizer, teams and standings had no measured page overflow, button overlap or developer text. Admin table has its own scroll region. Native confirmation dialogs exercised separately. No unexpected HTTP or console errors. Expected 409s produced matching browser resource messages. |

### Findings and retests

The first PostgreSQL assertion looked for an untruncated CHECK suffix and failed. Checking the validated expression fixed it. The first responsive probe on `abea513` identified squeezed desktop Admin navigation and a mobile hero wider than its grid. CSS corrections passed all 45 combinations on `219fd32` and `775a1ec`. The first timer probe failed because its instrumentation function was never invoked. Calling it before page load allowed the interval assertions to run. These fixes did not change earlier run results. Release evidence is tracked in the [review log](REVIEW_LOG.md#refinement).

<a id="refinement-main"></a>
### RUN-009 post-merge verification · 29 December 2026 (UTC+07)

[PR #43](https://github.com/akira-aswell/sports-booking-management-system/pull/43) passed [Actions #17](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/52521451770) on `2f96ca13c5ddd5d57beb3653a3b1120ed5f6c175`. GitHub merged that exact head into `784dcf4c8411deecfc49836d0da56e466e125bf3`. Application release [4cc49be74ba4f105a95c940a4375061fc777ff3e](https://github.com/akira-aswell/sports-booking-management-system/commit/4cc49be74ba4f105a95c940a4375061fc777ff3e) passed [Actions #18 on main](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/52521636191). Backend, frontend and postgres succeeded in both runs. The merge tree matched the PR head. Only documentation changed between the last browser regression on `775a1ec` and the PR head.

| Verification on merged main | Observed |
|---|---|
| Fetch, switch to main and pull --ff-only | PASS. Clean local main and origin/main both at 4cc49be. |
| Backend regression and fresh SQLite migration | PASS. 25 passed in 40.47s, one Starlette deprecation warning. Alembic 0002_complete. |
| TypeScript and Vite via npm run build | PASS. Node 22 build image, read-only source and index from main, 1598 modules. |
| Rebuild and start isolated Compose project | PASS. PostgreSQL ready and API healthy before Nginx. Health direct and proxied, Swagger, root and /owner/bookings all returned 200. |
| PostgreSQL and data preservation | PASS. 8/8 integration checks in 1.09s. SQL completed with all six exception sets empty. The QA database retained all 24 bookings through stack recreation. No existing user volume was attached or modified. |
| Chrome via Nginx | PASS. Search, completed knockout, cancellation and rejection, owner queues, matching saved code, badge, admin dashboard and health. No HTTP or console errors in this smoke test. |
| Traceability | PASS. All 90 unique AC/TC pairs agreed in order across the UC files, test catalog, Markdown and CSV. All listed code targets existed. |

The 50-worker and full A01–A18 evidence above belongs to the pre-merge application code. This post-merge smoke check did not generate additional bookings. See [release decision](REVIEW_LOG.md#refinement-acceptance).
