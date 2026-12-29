# Acceptance test catalog

**Baseline approved on 2026-12-29** for all 76 scenarios and expected outcomes, including the updated roster in TC-012-01. See [team approval](REVIEW_LOG.md#approvals).

The [refinement](REVIEW_LOG.md#refinement) adds 14 cases within the existing use cases.

Look up coverage gaps and results by test ID in the [traceability matrix](../../specs/TRACEABILITY_MATRIX.md). Record each run and its evidence in the [execution log](TEST_EXECUTION_LOG.md).

Execution protocol: use an isolated demo DB, create known fixtures, capture actual HTTP status and JSON/DB evidence, restore or remove disposable test data. Never record PASS before execution. The source test suite uses SQLite fixtures; PostgreSQL-specific checks require PostgreSQL.

## UC-001 — Register account

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-001-01 | UC-001-AC-01 | New valid PLAYER | Register | 201 and PLAYER identity |
| TC-001-02 | UC-001-AC-02 | Existing email | Register again | 409; no duplicate |
| TC-001-03 | UC-001-AC-03 | Requested ADMIN role | Register | 422; no privileged account |
| TC-001-04 | UC-001-AC-04 | Valid OWNER | Register | 201 and OWNER identity |

## UC-002 — Authenticate and authorize

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-002-01 | UC-002-AC-01 | Valid player | Login then GET /api/auth/me | 200 and PLAYER role |
| TC-002-02 | UC-002-AC-02 | No token | GET /api/auth/me | 401 |
| TC-002-03 | UC-002-AC-03 | Player token | POST /api/sports | 403 |
| TC-002-04 | UC-002-AC-04 | Invalid password or disabled account | Login | 401 |

## UC-003 — Search and inspect courts

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-003-01 | UC-003-AC-01 | Matching active court | Apply keyword/district/sport filters | Correct court and total returned |
| TC-003-02 | UC-003-AC-02 | Court above maximum price | Filter | Not returned |
| TC-003-03 | UC-003-AC-03 | Minimum price exceeds maximum | Search | 422 |
| TC-003-04 | UC-003-AC-04 | Inactive court or sport | Search | Excluded from list |

## UC-004 — Manage courts

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-004-01 | UC-004-AC-01 | Owner and valid sport | Create court | 201; seven initial opening-hour rows |
| TC-004-02 | UC-004-AC-02 | Player or different owner | Create / modify another owner court | 403 |
| TC-004-03 | UC-004-AC-03 | Own court | Change price | 200 and updated amount |
| TC-004-04 | UC-004-AC-04 | Inactive sport or invalid input | Create court | 422; no court created |

## UC-005 — Manage opening hours and maintenance

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-005-01 | UC-005-AC-01 | Repeated weekday or closing before opening | Replace hours | 422 |
| TC-005-02 | UC-005-AC-02 | Valid hours | Replace twice | 200 both times without duplicate weekday |
| TC-005-03 | UC-005-AC-03 | Future maintenance | Create and inspect availability | 201; affected slots blocked; delete 204 |
| TC-005-04 | UC-005-AC-04 | Existing active allocation (Sprint 2) | Create overlapping maintenance | 409; allocation preserved |
| TC-005-05 | UC-005-AC-05 | Existing future allocation (Sprint 2) | Replace hours excluding it | 409; previous hours preserved |

## UC-006 — Check court availability

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-006-01 | UC-006-AC-01 | Maintenance interval | Query date | Blocked slots plus other available slots |
| TC-006-02 | UC-006-AC-02 | No opening hours that day | Query date | Empty slots |
| TC-006-03 | UC-006-AC-03 | Active reservation (Sprint 2) | Query overlapping date | Occupied slot is unavailable |
| TC-006-04 | UC-006-AC-04 | Duration below court minimum | Query | 422 |
| TC-006-05 | UC-006-AC-05 | Active court, sport locked | Open direct detail and query availability | 200 with suspension notice, no slots or checkout |

## UC-007 — Create reservation

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-007-01 | UC-007-AC-01 | Valid free slot | Create booking | 201; PENDING and UNPAID; slot occupied |
| TC-007-02 | UC-007-AC-02 | Same court and occupied interval | Create overlapping booking | 409; original booking intact |
| TC-007-03 | UC-007-AC-03 | Valid free slot | Send 50 concurrent identical requests on PostgreSQL | Exactly one 201 and 49 HTTP 409; one active allocation |
| TC-007-04 | UC-007-AC-04 | Naive/past time, invalid duration or overnight | Create booking | 422; no write |
| TC-007-05 | UC-007-AC-05 | Maintenance or outside hours | Create booking | 409; no write |
| TC-007-06 | UC-007-AC-06 | Price 200000 per hour and 90 minutes | Create booking | Total 300000.00 using decimal arithmetic |
| TC-007-07 | UC-007-AC-07 | Existing booking and free slot selected before lock | Lock sport, submit stale selection and direct court ID, then unlock | 409 while locked, no booking, payment, allocation or notification written. Existing order intact. Retry after unlock returns 201 |

## UC-008 — View and decide bookings

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-008-01 | UC-008-AC-01 | Own PENDING booking | Owning owner approves | 200; CONFIRMED |
| TC-008-02 | UC-008-AC-02 | Player or unrelated owner | Approve | 403 |
| TC-008-03 | UC-008-AC-03 | PENDING booking | Owning owner rejects | 200; REJECTED and slot released |
| TC-008-04 | UC-008-AC-04 | Non-PENDING booking | Approve/reject | 409 |
| TC-008-05 | UC-008-AC-05 | Player | List scope=all or scope=owner | 403 |
| TC-008-06 | UC-008-AC-06 | Owner has over 200 orders and another owner has orders | Switch six tabs and page through results | Counts and rows scoped before pagination. Only CONFIRMED with SUBMITTED appears in payment queue |
| TC-008-07 | UC-008-AC-07 | Pending orders with distinct and tied dates | Open owner list and sort by rental or creation in both directions | Defaults to earliest rental in pending. Stable ID tie-break and Vietnam times |
| TC-008-08 | UC-008-AC-08 | Owner views pending and confirmed orders | Review actions, dismiss then accept rejection | Pending offers approve and reject only. Rejection notifies player, releases slot and shows REJECTED |

## UC-009 — Cancel or reschedule reservation

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-009-01 | UC-009-AC-01 | Confirmed unpaid booking | Player reschedules to free slot | 200; PENDING; prior slot reusable |
| TC-009-02 | UC-009-AC-02 | Paid booking before start | Cancel | 200; REFUND_REVIEW and slot released |
| TC-009-03 | UC-009-AC-03 | Submitted or paid booking | Reschedule | 409; original reservation unchanged |
| TC-009-04 | UC-009-AC-04 | Booking already started | Cancel | 409 |
| TC-009-05 | UC-009-AC-05 | New slot occupied | Reschedule | 409; original allocation retained |
| TC-009-06 | UC-009-AC-06 | Future confirmed booking with submitted payment or already started order | Inspect actions, confirm eligible cancellation | Only eligible cancellation shown. CANCELLED differs from REJECTED. Release, notify and mark REFUND_REVIEW for submitted payment |

## UC-010 — Submit and verify demo payment

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-010-01 | UC-010-AC-01 | Confirmed unpaid booking | Submit reference | 200; SUBMITTED |
| TC-010-02 | UC-010-AC-02 | Confirmed submitted reference | Owner confirms | 200; PAID |
| TC-010-03 | UC-010-AC-03 | Pending booking | Submit reference | 409 |
| TC-010-04 | UC-010-AC-04 | Unsubmitted or non-confirmed booking | Confirm | 409 |
| TC-010-05 | UC-010-AC-05 | Vietnamese, long or missing components and ID over four digits | Create booking and reload after sport rename | Uppercase ASCII reference up to 100 characters with full ID. Use neutral fallback for missing data |
| TC-010-06 | UC-010-AC-06 | Confirmed order and historical nonempty reference | Player and owning owner copy code. Submit, repeat with legacy payload and verify | Same code, amount and payment state across authorized views. No replacement or automatic approval |
| TC-010-07 | UC-010-AC-07 | Unrelated player and owner | Read detail and lists, attempt payment operations | 403 for unauthorized detail or changes. Scoped lists never disclose the code. Admin retains access |

## UC-011 — Read in-app notifications

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-011-01 | UC-011-AC-01 | Booking lifecycle events | Read own notifications | 200; events present |
| TC-011-02 | UC-011-AC-02 | Owned unread notification | Mark read | 200; read=true |
| TC-011-03 | UC-011-AC-03 | Another user notification ID | Mark read | 404; no mutation |
| TC-011-04 | UC-011-AC-04 | No token | List | 401 |
| TC-011-05 | UC-011-AC-05 | More than 100 unread notifications for one recipient | Query count, mark one twice, try another account | Exact private count independent of list limit, single decrement, 401 without token |
| TC-011-06 | UC-011-AC-06 | Signed-in recipient with new events | Refresh after login, focus or 30 seconds, mark read, sign out and switch account | Red count capped at 99+, hidden at zero. One poller, no previous account count |

## UC-012 — Manage teams and members

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-012-01 | UC-012-AC-01 | Authenticated user | Create team and add member | 201 then 200 with the updated roster including the new member and ID, consistent with GET |
| TC-012-02 | UC-012-AC-02 | Existing member name | Add same name with case change | 409 |
| TC-012-03 | UC-012-AC-03 | Non-captain non-admin | Modify roster | 403 |
| TC-012-04 | UC-012-AC-04 | 40 members | Add one | 409 |

## UC-013 — Create tournament and review registrations

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-013-01 | UC-013-AC-01 | Valid organizer/admin and active sport | Create | 201; OPEN |
| TC-013-02 | UC-013-AC-02 | Open tournament and own team | Register then approve | 201 then 200 |
| TC-013-03 | UC-013-AC-03 | Already registered team | Register again | 409 |
| TC-013-04 | UC-013-AC-04 | Capacity reached or status not OPEN | Register | 409 |
| TC-013-05 | UC-013-AC-05 | Other organizer | Review registration | 403 |

## UC-014 — Generate fixtures and schedule matches

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-014-01 | UC-014-AC-01 | Four approved round robin teams | Generate fixtures | Six matches |
| TC-014-02 | UC-014-AC-02 | Four approved knockout teams | Generate fixtures | Two first-round matches |
| TC-014-03 | UC-014-AC-03 | Scheduled match occupying a court | Try overlapping booking | 409 |
| TC-014-04 | UC-014-AC-04 | Wrong sport / outside tournament dates | Schedule | 422 |
| TC-014-05 | UC-014-AC-05 | Same team scheduled in same tournament at same time on another court | Schedule | 409 |
| TC-014-06 | UC-014-AC-06 | Invalid knockout team count | Generate fixtures | 422 |

## UC-015 — Record results and standings

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-015-01 | UC-015-AC-01 | Four-team knockout | Finish semifinals then final | Final generated; tournament COMPLETED |
| TC-015-02 | UC-015-AC-02 | Prior round after final created | Edit score | 409 |
| TC-015-03 | UC-015-AC-03 | Knockout match | Submit tied score | 422 |
| TC-015-04 | UC-015-AC-04 | Round robin results | Read standings | 3 win / 1 draw / 0 loss; ordered by tie-breaks |
| TC-015-05 | UC-015-AC-05 | Open or in-progress tournament | Cancel as organizer | CANCELLED; active match allocations released |

## UC-016 — Maintain sports catalog

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-016-01 | UC-016-AC-01 | Admin | Create sport | 201; available in public list |
| TC-016-02 | UC-016-AC-02 | Player or unauthenticated user | Create sport | 403 or 401 |
| TC-016-03 | UC-016-AC-03 | Inactive sport | Public list | Not returned |
| TC-016-04 | UC-016-AC-04 | Unused sport and sports referenced by courts or tournaments | Confirm deletion as Admin and try as Owner | 204 only for unused sport, 409 for references, 403 for Owner. Preserve related rows |
| TC-016-05 | UC-016-AC-05 | Admin creating court and Owner creating court | Add sport inline and save court | Admin sees refreshed selector with new sport selected. Owner cannot add sports |
| TC-016-06 | UC-016-AC-06 | Admin creating or renaming a sport | Submit padded, blank or duplicate name | Trim before 2–100 length validation, 422 invalid, 409 database duplicate with Vietnamese feedback |

## UC-017 — Administer users and overview

| Test ID | AC | Setup / data | Action | Expected |
|---|---|---|---|---|
| TC-017-01 | UC-017-AC-01 | Player | Open admin overview | 403 |
| TC-017-02 | UC-017-AC-02 | Admin | Open overview | 200 |
| TC-017-03 | UC-017-AC-03 | Current admin | Deactivate self | 409 |
| TC-017-04 | UC-017-AC-04 | Other account | Deactivate then attempt login | Login 401 |
