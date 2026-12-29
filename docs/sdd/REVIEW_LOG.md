# Specification and engineering review log

## Approvals

**Team consensus confirmed by Khánh (Project Leader) on 29 December 2026.**

Khánh confirmed the agreement of all six team members for the local course demonstration. The scope covers architecture (Khánh), database (Hùng), backend (Tuấn), frontend (Vinh), booking and integration (Vũ), and business analysis and QA (Khoa). This record relies on the Leader's confirmation. It makes no claim of individual signatures, a meeting or separate GitHub reviews.

| Review | Approved scope on 2026-12-29 | Business | Technical | Evidence |
|---|---|---|---|---|
| REV-001 | Sprint 1 · BR-001–003 and catalog in BR-007 · UC-001–006, UC-016 | Approved | Approved | Identity, roles, active catalog, discovery, owner forms, hours and maintenance. A01–A02 and A09–A10. |
| REV-002 | Sprint 2 · BR-004–005 and occupancy extensions to UC-005/006 · UC-007–011 | Approved | Approved | Booking, conflicts, payment markers, cancellation, changes and notifications. A03–A08, A18 and TC-007-03. |
| REV-003 | Sprint 3 · BR-006 and administration in BR-007 · UC-012–015, UC-017 | Approved | Approved | Roster integrity, registration, fixtures, scheduling, scores, Admin and integrated Compose. A11–A17 and PostgreSQL mixed allocation checks. |

- **Development Approval — Approved** on 2026-12-29 by the consensus above. Scope includes [7 business requirements](../../specs/business-requirements/README.md), [17 use cases and 76 acceptance criteria](../../specs/use-cases/README.md), the agreed technical scope and the seven [accepted ADRs](../adr/).
- **QA Approval — Approved** on 2026-12-29 by the same confirmation for the [76 test cases](TEST_CASES.md), defect verification and demo acceptance subject to technical checks. [RUN-008](TEST_EXECUTION_LOG.md#run-008) records actual executions separately.
- **OD-01–09 — CLOSED** on 2026-12-29 following implementation checks. The [register](../../specs/OPEN_DECISIONS.md) records the compatibility decisions from REV-003. This retains the existing local scope for booking holds, buffer handling, start times, team conflicts, simulated payment and direct court access.
- **ADR-001–007 — Accepted** on 2026-12-29 following comparison with the deployed architecture. PostgreSQL and shared allocation protect booking and match occupancy. FastAPI enforces authorization, React uses the API through Nginx and Compose, and demo payments remain independent.

## Acceptance

| Gate | Decision | Basis |
|---|---|---|
| Development | Approved for integration | [Implementation and fixes](../TEST_RESULTS.md#known-issues), verified API/UI contracts, 15 passing pytest functions, unchanged migration history and no outstanding critical defect in scope. |
| QA Gate | PASS for the local demo | [RUN-008](TEST_EXECUTION_LOG.md#run-008), [76 mapped expectations](../../specs/TRACEABILITY_MATRIX.md), A01–A18, fresh Compose, PostgreSQL checks and resolved findings. |
| Final Acceptance | **Accepted for the local demo on 2026-12-29** | The [Leader-confirmed decision](#approvals) applies to [main at f0d9976](https://github.com/akira-aswell/sports-booking-management-system/commit/f0d997643fe6c6866eb45ff13f26caca92bc994d) after [PR #41](https://github.com/akira-aswell/sports-booking-management-system/pull/41), successful [PR CI](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/52450460651), successful [main CI](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/52450578301) and [post-merge verification](TEST_EXECUTION_LOG.md#post-merge-verification). |

GitHub reported no required reviews for main, no pending reviewer requests and no review submissions on PR #41. The team decision is recorded here separately. No review was bypassed.

The review covers the educational demo with fictional fixtures, manual handling of pending bookings and simulated payments. [Deployment limitations](../LIMITATIONS_AND_DEPLOY.md) remain in force. GitHub rules apply independently of team approval.

## Change record

| Date | Scope | Change and rationale | Source |
|---|---|---|---|
| 2026-12-29 | REV-001–003, OD-01–09, ADR-001–007 | Ratified the reconstructed baseline and compatibility decisions after tracing requirements through tests and checking the implementation. The original 2026-11-27 reconstruction date is unchanged. | [Leader confirmation](#approvals) |
| 2026-12-29 | UC-004/007/009/012/014, DB-03/05/06, NFR-03/06 | Verified positive price entry, visible conflicts, UTC and duration checks, roster and court responses, catalog inventory and API startup. TC-012-01 now verifies the returned roster as well as status codes. | [RUN-008](TEST_EXECUTION_LOG.md#run-008) |
| 2026-12-29 | Final Acceptance | Verified the merged tree, backend and frontend CI, local regression, PostgreSQL integrity and proxied API health. The accepted application is the one delivered by PR #41. | [Integration evidence](TEST_EXECUTION_LOG.md#post-merge-verification) |

## REV-003 review materials

Historical checkpoint. The statuses below describe the evidence available on 23 December. [Original proposals and questions](https://github.com/akira-aswell/sports-booking-management-system/blob/9af14f8b62078c8398aad638cb8e3f457c59b4fa/docs/sdd/REVIEW_LOG.md#proposed-decisions-for-discussion).

Prepared on 23 December 2026 (UTC+7) for the **22 December checkpoint**. Business review, technical review and the demo decision were pending at that time. No submitted reviewer approvals were found on PRs #35–#39.

The [Brownfield SDD baseline](../../specs/README.md) was reconstructed on 27 November from an existing prototype. The [seven BRs](../../specs/business-requirements/README.md) and [17 use cases](../../specs/use-cases/README.md) were drafts at that checkpoint. The [test catalog](TEST_CASES.md) and [matrix](../../specs/TRACEABILITY_MATRIX.md) match all 76 AC/TC pairs. QA records PASS for each stated expectation in RUN-007. Sprint 3 accounts for 24 pairs across BR-006 (UC-012–015) and BR-007 (UC-017). The matrix combines pytest, browser, API and SQL evidence.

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

<a id="refinement"></a>
## Final refinement scope · 2026-12-29

Khánh (Leader/Architecture) confirmed team approval in the implementation request after PR #42. It covers the revised OD-08, automatic demo references, owner queues and actions, private unread badges, safe catalog maintenance, UI cleanup and PostgreSQL CI. The 14 additional AC/TC pairs specify this scope. OD-01–07 and OD-09 and the seven accepted ADRs are unchanged. This approval covers the requested behavior. Release verification and any GitHub reviews are recorded separately.

[RUN-009](TEST_EXECUTION_LOG.md#run-009) passed the local QA gate on `775a1ec`. Revised OD-08 is CLOSED after live rejection, preservation and reactivation checks. The seven previous issue dispositions remain unchanged. CI and merged-main verification are separate release gates. No independent GitHub approval is claimed.

<a id="refinement-acceptance"></a>
## Refinement acceptance · 29 December 2026

| Gate | Result | Evidence |
|---|---|---|
| Integration | Merged | [PR #43](https://github.com/akira-aswell/sports-booking-management-system/pull/43) merged at the verified head after [Actions #17](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/52521451770). No submitted GitHub reviews or pending reviewer requests were reported. The normal merge API was used. |
| QA Gate | PASS | [RUN-009](TEST_EXECUTION_LOG.md#run-009), including the revised OD-08 regression, A01–A18, PostgreSQL 16, 50 concurrent requests and the responsive retest. No remaining blocker identified for the course demo. |
| Final Acceptance | **Accepted for the local course demo under the authorized release criteria** | Application release [4cc49be](https://github.com/akira-aswell/sports-booking-management-system/commit/4cc49be74ba4f105a95c940a4375061fc777ff3e), [main Actions #18](https://github.com/akira-aswell/sports-booking-management-system/actions/runs/52521636191) and [post-merge checks](TEST_EXECUTION_LOG.md#refinement-main). |

This records the outcome of the release checks authorized by Khánh. It does not assert a new human signature or independent GitHub approval. The earlier acceptance of PR #41 remains historical. The follow-up documentation change records the release and carries no application changes.
