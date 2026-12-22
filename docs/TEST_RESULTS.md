# Sprint 3 regression results

On 22 December 2026, all 10 backend regression tests and the seven browser scenarios A11–A17 passed on [main at 37b2bca](https://github.com/akira-aswell/sports-booking-management-system/commit/37b2bcaf5dfbcd31c4242b44f010f715a66f57a6). The three 404 failures recorded in RUN-006 no longer reproduce after [PR #36](https://github.com/akira-aswell/sports-booking-management-system/pull/36). One response inconsistency remains in the team API. Release approval is pending.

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

### Team roster response needs review

Create an empty team, then add one member via `POST /api/teams/{id}/members`. The request returned 200 with zero members in the response. The next GET returned one member, and the captain saw that member after the UI refreshed its data. A11 passed for the visible roster. A client that relies on the POST response alone can still display stale data. Tuấn should review the response and add an assertion for its member list.

### Database verification query

The check-constraint lookup in `docs/sdd/DB_VERIFICATION.sql` returned only the exclusion constraint by name. A separate catalog lookup found the booking and allocation checks under prefixed names such as `ck_court_allocations_ck_allocation_single_source`. All six data-integrity queries returned zero exception rows. Hùng should review the name filter before relying on it to inventory constraints.

## Reproducing the checks

1. Check out the tested revision in an isolated directory. In `backend`, install `requirements-dev.txt` and run `python -m pytest -q --tb=no -rA`. In `frontend`, run `npm install` and `npm run build`.
2. Use an empty local PostgreSQL 16 database. Configure the development connection, enable demo seeding, run `alembic upgrade head` and `python -m app.seed`, then start the app. Serve the built frontend with same-origin access to `/api`. The local run used Uvicorn and static assets with a browser-route fallback. It did not exercise the Compose gateway.
3. Follow the [booking concurrency procedure](sdd/POSTGRES_VERIFICATION.md) on a fresh future slot. Use 50 workers and independently check [database invariants](sdd/DB_VERIFICATION.sql). Reusing a taken slot changes the expected counts.
4. Repeat [A11–A17](DEMO_AND_QA.md#3-manual-end-to-end-acceptance-checklist) with separate captain, organizer and administrator sessions. Use a disposable account for the lock test. Confirm the prior session and a new login both return 401.

Khoa owns QA for this run. The [prototype report](https://github.com/lehung20306/sports-booking-management-system/blob/00b9406/docs/TEST_RESULTS.md) informed the structure only. Results above come from the team revision and [CI run 6](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/50966503667). This report records automated verification. Team review and the release decision remain separate.
