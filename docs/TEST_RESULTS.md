# Integrated demo regression

[RUN-009](sdd/TEST_EXECUTION_LOG.md#run-009) passed local regression on 29 December 2026. The suite grew from 15 to 25 backend tests, plus eight live PostgreSQL checks. A01–A18 and 45 responsive page/size combinations passed after retests. The 14 added AC/TC pairs bring the catalog to 90. The [post-merge checks](sdd/TEST_EXECUTION_LOG.md#refinement-main) and [acceptance record](sdd/REVIEW_LOG.md#refinement-acceptance) cover application release `4cc49be`.

On 29 December 2026, [RUN-008](sdd/TEST_EXECUTION_LOG.md#run-008) passed the integrated demo checks after corrections. The [matrix](../specs/TRACEABILITY_MATRIX.md) records 76 expectations across 15 pytest functions, browser scenarios A01–A18, additional API requests and PostgreSQL queries. See the [review record](sdd/REVIEW_LOG.md#acceptance) for the release decision.

## Known issues

| Finding | Status on 2026-12-29 | Fix and verification |
|---|---|---|
| UC-012 member POST returned a stale roster | CLOSED | Append through the ORM relationship. TC-012-01 and A11 compared the member ID and roster with GET. Duplicate, unauthorized and capacity checks passed. |
| DB-03/05/06 inventory missed prefixed and truncated CHECK names | CLOSED | Select by relation and type. PostgreSQL returned four validated CHECKs and the exclusion. All six exception queries were empty. |
| UC-007 duration validation truncated seconds | CLOSED | Validate the exact interval. TC-007-04 rejected an extra second and TC-007-06 kept off-grid 90-minute play valid. |
| UC-014 timezone loss in SQLite and missing court name in schedule response | CLOSED | Normalize tournament dates to UTC before storage and assign the court relationship. Tests verified first assignment, moves, conflicts and agreement with persisted state. |
| UC-004 price input blocked ordinary VND amounts | CLOSED | Match the positive two-decimal API input. Chrome accepted 150000 and 200000 and A09 created a court. |
| NFR-03 transient 502 on fresh startup | CLOSED | Nginx waits for API health. A clean Compose startup returned ok through the gateway. |
| NFR-06 second player received a silent 409 | CLOSED | A04 showed an alert, cleared the selection and disabled the newly occupied slot in the second browser session. |

The Starlette TestClient deprecation warning remains informational. The [demo limitations](LIMITATIONS_AND_DEPLOY.md) describe exclusions from project scope.

## Historical results from 22 December 2026

On 22 December 2026, all 10 backend regression tests and the seven browser scenarios A11–A17 passed on [main at 37b2bca](https://github.com/akira-aswell/sports-booking-management-system/commit/37b2bcaf5dfbcd31c4242b44f010f715a66f57a6). The three 404 failures recorded in RUN-006 no longer reproduce after [PR #36](https://github.com/akira-aswell/sports-booking-management-system/pull/36). The team API response and release approval were outstanding at that checkpoint.

## Verification on the integrated application

| Check | Result | Evidence |
| --- | --- | --- |
| Windows, Python 3.12.0, SQLite fixtures | PASS | `python -m pytest -q --tb=no -rA` in `backend` exited 0. All 10 passed in 23.56 s. The single Starlette warning concerns its deprecated TestClient use of httpx. |
| [Backend CI](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/50966503667/job/157341330465) | PASS | Python 3.12 on Linux. Pytest reported 10 passed and one warning in 4.21 s. Alembic upgraded the SQLite CI database through `0002_complete`. |
| [Frontend CI](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/50966503667/job/157341331043) | PASS | Node 22 completed the TypeScript and Vite build. The local build also passed with Node 20.17.0 and Vite 5.4.21. |
| PostgreSQL 16.16 | PASS | A new disposable database migrated through `0002_complete` and loaded the demo seed. Both `btree_gist` and `no_active_allocation_overlap` were present. |
| Concurrent bookings | PASS | Court 10, 30 December 2026, 18:00–19:00 UTC+07. Of 50 requests, one returned 201 and 49 returned 409. Booking 9 had one active allocation. SQL found zero active overlap pairs. |
| Chromium browser and PostgreSQL | PASS for A11–A17 | Playwright 1.58.2 drove Chromium 159.0.8154.6 against the built React UI and the integrated FastAPI routers. Supplemental API and SQL checks verified conflicts, permissions and persistence. |

## What changed since the failed run

The player now receives 403 on `GET /api/admin/overview`. The admin receives 200. Creating round-robin and knockout tournaments now returns 201. The four-team round robin produced six matches. The two semifinal winners advanced to a final, and recording the final score closed the knockout tournament.

### Original team roster finding

Create an empty team, then add one member via `POST /api/teams/{id}/members`. The request returned 200 with zero members in the response. The next GET returned one member, and the captain saw that member after the UI refreshed its data. A11 passed for the visible roster. A client that relies on the POST response alone can still display stale data. RUN-008 adds that assertion.

### Database verification query

The check-constraint lookup in `docs/sdd/DB_VERIFICATION.sql` returned only the exclusion constraint by name. A separate catalog lookup found the booking and allocation checks under prefixed names such as `ck_court_allocations_ck_allocation_single_source`. All six data-integrity queries returned zero exception rows. RUN-008 verifies the corrected inventory.

## Reproducing the checks

1. Check out the tested revision in an isolated directory. In `backend`, install `requirements-dev.txt` and run `python -m pytest -q --tb=no -rA`. In `frontend`, run `npm install` and `npm run build`.
2. Use an empty local PostgreSQL 16 database. Configure the development connection, enable demo seeding, run `alembic upgrade head` and `python -m app.seed`, then start the app. Serve the built frontend with same-origin access to `/api`. The local run used Uvicorn and static assets with a browser-route fallback. It did not exercise the Compose gateway.
3. Follow the [booking concurrency procedure](sdd/POSTGRES_VERIFICATION.md) on a fresh future slot. Use 50 workers and independently check [database invariants](sdd/DB_VERIFICATION.sql). Reusing a taken slot changes the expected counts.
4. Repeat [A11–A17](DEMO_AND_QA.md#3-manual-end-to-end-acceptance-checklist) with separate captain, organizer and administrator sessions. Use a disposable account for the lock test. Confirm the prior session and a new login both return 401.

Khoa owns QA for this run. The [prototype report](https://github.com/lehung20306/sports-booking-management-system/blob/00b9406/docs/TEST_RESULTS.md) informed the structure only. Results above come from the team revision and [CI run 6](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/50966503667). This report records automated verification. Team review and the release decision remain separate.
