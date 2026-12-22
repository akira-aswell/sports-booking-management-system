# Specification and engineering review log

No approvals are recorded. Suggested reviewers are Khoa or the stakeholder delegate for business requirements and Khánh for architecture. Each reviewer must confirm their own decision.

| Review ID | Scope | Business reviewer/date | Technical reviewer/date | Walkthrough / notes | Decision / PR |
|---|---|---|---|---|---|
| REV-001 | Sprint 1 baseline | Pending | Pending | Not held | Pending |
| REV-002 | Sprint 2 booking, DB, payment and notifications | Pending | Pending | Not held | Pending |
| REV-003 | Sprint 3 teams, tournaments, Admin and integration | Pending | Pending | [Review materials](#rev-003-review-materials) prepared. Walkthrough pending. | Pending |

## REV-003 review materials

Prepared on 23 December 2026 (UTC+7) for the **22 December checkpoint**. Business review, technical review and the demo decision are **Pending**. No submitted reviewer approvals were found on PRs #35–#39.

The [Brownfield SDD baseline](../../specs/README.md) was reconstructed on 27 November from an existing prototype. The [seven BRs](../../specs/business-requirements/README.md) and [17 use cases](../../specs/use-cases/README.md) remain drafts. The [test catalog](TEST_CASES.md) and [matrix](../../specs/TRACEABILITY_MATRIX.md) match all 76 AC/TC pairs. QA records PASS for each stated expectation in RUN-007. Sprint 3 accounts for 24 pairs across BR-006 (UC-012–015) and BR-007 (UC-017). The matrix combines pytest, browser, API and SQL evidence.

### Verified against Git and GitHub

| Merge into `main` | Scope | Evidence |
|---|---|---|
| 20 Dec · [#35](https://github.com/akira-aswell/sports-booking-management-system/pull/35) · `027ff1d` | Added [fullstack CI](../../.github/workflows/ci.yml). | [Run #2](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/50643558150) failed at pytest. The frontend build passed. |
| 20 Dec · [#36](https://github.com/akira-aswell/sports-booking-management-system/pull/36) · `a0d4c82` | Restored router registration, demo seed, React routes, navigation and search-page introduction from ZIP B. | [Run #4](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/50647827958) passed after integration. |
| 22 Dec · [#37](https://github.com/akira-aswell/sports-booking-management-system/pull/37) · `37b2bca` | Added the [deployment guide](../LIMITATIONS_AND_DEPLOY.md) and [PowerShell health check](../../scripts/healthcheck.ps1). | [Run #6](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/50966503667) **PASS** on `37b2bcaf5dfbcd31c4242b44f010f715a66f57a6`. Both jobs succeeded. |
| 22 Dec · [#38](https://github.com/akira-aswell/sports-booking-management-system/pull/38) · `e2d1519` and [#39](https://github.com/akira-aswell/sports-booking-management-system/pull/39) · `7380a10` | Added the [QA report](../TEST_RESULTS.md), RUN-007 and matrix updates. Only documentation and traceability changed after #37. | [Run #10](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/51009143201) **PASS** on [main at 7380a10](https://github.com/akira-aswell/sports-booking-management-system/commit/7380a1070e59536fd567cbdceedef25b41947426). |

CI covers pytest, the SQLite Alembic upgrade and the TypeScript/Vite build. PostgreSQL, browser and Compose results come from separate runs below.

The five files restored by `cce9706` in [PR #36](https://github.com/akira-aswell/sports-booking-management-system/pull/36/files) have identical Git blobs in [ZIP B at `00b9406`](https://github.com/lehung20306/sports-booking-management-system/tree/00b940614a25f6b8de60ff2454cc3e0da447884d), `a0d4c82` and `7380a10`. Their SHA-256 values match the 20 December report. Three earlier frontend differences remain outside that import (`Ui.tsx`, `NotificationsPage.tsx` and `types.ts`).

### Reported test results and gaps

These are prior execution records. No application tests were rerun during this documentation review.

| Source | Reported outcome | Limits |
|---|---|---|
| [RUN-006](TEST_EXECUTION_LOG.md#run-006--regression-on-updated-main-after-pr-33), 19 Dec · `b86d37b` | **FAIL**. Seven tests passed and three received 404 on Admin overview or tournament creation. | Predates the router integration. |
| Local `BAO_CAO_SPRINT_3.md`, 20 Dec · `integration/s3-final` | Windows pytest went from 7 passed / 3 failed to 10 passed. The report records a successful Compose build, PostgreSQL 16.16 migration and seed, and selected Chrome flows through Nginx. TC-007-03 used court 1, booking 11, later cancelled. | Read outside the repository. The tested tree was `bb91e38` plus five uncommitted files. The extra check on the add-member response **failed**. The existing database and full manual walkthrough were **NOT RUN**. |
| [RUN-007](TEST_EXECUTION_LOG.md#run-007), 22 Dec · `37b2bca` | **PASS within scope**. All 10 pytest tests and A11–A17 passed with supplemental API and SQL checks. PostgreSQL 16.16 reached `0002_complete` with `btree_gist` and `no_active_allocation_overlap`. TC-007-03 used court 10, booking 9. | Chromium used Uvicorn directly, bypassing the Compose gateway. The three earlier 404 failures did not recur. |

Both TC-007-03 reports record one HTTP 201, 49 HTTP 409, one active allocation for the tested slot and zero active overlap pairs. The [Sprint 2 checklist](../DEMO_AND_QA.md) records rehearsal feedback and defers A11–A17. RUN-007 covers those seven scenarios separately. The formal Sprint 2 browser run (RUN-004) remains **NOT RUN**.

### Proposed decisions for discussion

All nine [open decisions](../../specs/OPEN_DECISIONS.md) remain **OPEN**. The proposals preserve the inspected ZIP B behavior for the local demo. The people listed are suggested contacts. Any policy change needs business and technical review under the [SDD workflow](WORKFLOW.md).

| ID and contacts | Proposed behavior to retain | Question for the walkthrough |
|---|---|---|
| OD-01 · Vũ / Khoa | UC-007–009. `PENDING` holds the slot immediately without automatic expiry. Rejection or cancellation releases it. | Is manual handling of unattended requests acceptable for the demo? |
| OD-02 · Vũ / Hùng | UC-009. The booking player or Admin can [reschedule](../../backend/app/api/bookings.py) a `PENDING` or `CONFIRMED` booking with `UNPAID` payment to a valid future slot. Only cancellation checks the original start. | Should an unpaid booking remain movable after its original start? TC-009-04 covers cancellation. TC-009-05 checks preservation on conflict. |
| OD-03 · Hùng / Vũ | UC-005–007, UC-014. Availability and scheduling check playing time against hours and maintenance. Occupancy includes the buffer. Owner edits check existing buffered allocations. Fees exclude the buffer. | Can the buffer extend past closing or into maintenance? Compare creating a slot first with editing hours or maintenance first. |
| OD-04 · Hùng / Vinh | UC-006/007/014. Availability steps by 30 minutes from opening. [Interval validation](../../backend/app/services/scheduling.py) checks the minimum duration and 30-minute multiples without requiring starts on the hour or half-hour. | Confirm how a 06:15 opening and an off-grid API start should appear in the UI. |
| OD-05 · Tuấn | UC-014-AC-05 / TC-014-05. Reject overlapping playing times for the same team in `SCHEDULED` matches within one tournament, even across courts. Shared court occupancy applies across tournaments. | Is the same-tournament limit acceptable? Cross-tournament team conflicts and concurrent team scheduling need separate evidence. |
| OD-06 · Khánh / Tuấn / Vinh | Keep the [Sprint 2 baseline](SPRINT_2_INTEGRATION.md) as history. [FastAPI](../../backend/app/main.py) exposes teams, tournaments and Admin under `/api`. [React](../../frontend/src/App.tsx) includes `/teams`, `/tournaments`, `/tournaments/:id`, `/organizer` and `/admin`. | Confirm seed data, role navigation and API permissions together on the demo build. |
| OD-07 · Khoa / Vũ | UC-009/010. Keep booking and simulated payment states separate. Cancelling a submitted or paid booking marks `REFUND_REVIEW`. No auto-completion or real refund. | Confirm that manual review and the Admin simulated amount are labelled clearly in the demo. |
| OD-08 · Khánh / Vũ | UC-003/006/007/016. Search filters inactive sports. Direct detail, availability and booking check court activity without a separate sport activity check. | Should existing links and bookings by court ID still work after disabling the sport? TC-003-04 covers search only. |
| OD-09 · Khánh | Consider `7380a10` for rehearsal. Its application code matches `37b2bca`. Keep each run tied to its tested revision and environment. | Which SHA will be demonstrated? Confirm Compose startup, health, migration, routes and browser results on that build. |

### Items for team review before the demo

| Area | Evidence and requested decision | Suggested contacts |
|---|---|---|
| Team roster · UC-012-AC-01 / TC-012-01 | Team creation returned 201 and [POST /api/teams/{team_id}/members](../../backend/app/api/tournaments.py) returned 200 as specified. The response omitted the new member. GET and the [refreshed UI](../../frontend/src/pages/TeamsPage.tsx) showed it. Decide whether this blocks the demo and whether to request a separate API change and response assertion. | Tuấn, Vũ, Vinh, Khoa |
| Database checks · ADR-001/004 | [DB_VERIFICATION.sql](DB_VERIFICATION.sql) filters by exact constraint names. QA found prefixed CHECK names through a separate catalog lookup. Confirm the inventory by table and type and review booking–match and match–match conflicts alongside TC-007-03. | Hùng, Tuấn |
| Architecture and demo | All [seven ADRs](../adr/) remain proposed. Review PostgreSQL and allocation (001/004) against the [database rules](../../specs/DATABASE_RULES.md). Walk through A11–A17, booking, role checks and demo payments against the [business rules](../../specs/BUSINESS_RULES.md) on Compose (002/003/005/006/007). | Khánh, Khoa and feature owners |

Record each confirmed outcome below with the actual date, scope, rationale, reviewer and evidence link. Keep unresolved items pending.

## Change record
| Date | UC / ADR / OD ID | Decision and rationale | Approver | Link |
|---|---|---|---|---|
| — | — | No decision recorded | — | — |
