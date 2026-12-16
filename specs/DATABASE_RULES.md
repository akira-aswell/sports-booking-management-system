# Database rules and invariants — Hùng

The existing DB-01–DB-10 rules are the baseline. The Sprint 3 section defines proposed implementation and verification targets for tournament integration (UC-012–015, especially UC-014). It is a planning specification, not evidence of implementation or team approval. Review open policies in `OPEN_DECISIONS.md` before introducing behavior changes.

| ID | Invariant | Enforcement / evidence target |
|---|---|---|
| DB-01 | Unique email and sport name; valid references among users, sports and courts | Initial schema, ORM, API tests UC-001/004/016 |
| DB-02 | Court prices and opening hours valid; one weekly interval per court/weekday | Initial migration/validation; UC-004/005 |
| DB-03 | Booking and allocation start precede end; booking amount nonnegative | 0002_complete check constraints |
| DB-04 | Each payment refers to one booking; no second payment row for same booking | Unique payments.booking_id and FK |
| DB-05 | Allocation has exactly one non-null booking_id or match_id; each reference unique | ck_allocation_single_source, UNIQUE keys |
| DB-06 | For same court no active half-open allocation overlaps | PostgreSQL btree_gist, no_active_allocation_overlap |
| DB-07 | Allocation end = business end + buffer; fee excludes buffer | Scheduling service and booking/match API; application invariant |
| DB-08 | Reject/cancel deactivate allocation; booking, payment, allocation and notification updates are transactional | Booking service and transaction tests |
| DB-09 | Time comparisons normalized to UTC; weekly hours use Asia/Ho_Chi_Minh | scheduling.utc, check_interval and availability |
| DB-10 | Team registration unique by tournament/team; two match teams distinct | 0002_complete unique/check constraints |

## Concurrency strategy
1. Obtain a PostgreSQL row lock on the court; expire cached hours/maintenance.
2. Check the requested interval against business rules and active occupancy.
3. Insert/update allocation in the same transaction as booking or match.
4. PostgreSQL exclusion constraint rejects overlaps at DB level even if an application precheck races; return 409 and roll back.

Do not rely on SQLite for the PostgreSQL guarantee. SQLite tests are useful for sequential API behavior but the migration only installs the exclusion constraint on PostgreSQL.

## Sprint 3 — tournament and shared allocation targets

Extend the existing booking allocation design to tournament matches. Preserve DB-01–DB-10, the current schema/migration history and the booking/payment lifecycle. The following targets are subject to review against the relevant UC/AC and business rules; they do not introduce new approved rule IDs.

| Related rule | Sprint 3 target | Enforcement / evidence target |
|---|---|---|
| DB-05/06 | Booking and match use the same `court_allocations` table. Each scheduled match has one allocation; active allocations for the same court must not overlap, regardless of source. | Existing unique/check constraints, PostgreSQL exclusion constraint, scheduling service, UC-014 conflict tests |
| DB-07/09 | Apply existing interval validation to matches: positive duration, future slot, applicable duration and local-day rules, opening hours and maintenance. Use the business interval for opening-hour/maintenance checks and the buffered allocation interval for court occupancy as the proposed compatibility baseline; OD-03/04 remain open. | Shared scheduling service, timezone and boundary tests; booking fee excludes buffer |
| DB-08 | Match scheduling and rescheduling must write match and allocation consistently in one transaction. Failed updates must preserve the prior state. Tournament cancellation must deactivate the affected match allocations in the same transaction as the lifecycle update. | Tournament API/service, transaction and cancellation tests |
| DB-05/10 | Match court must be compatible with the tournament sport; match business interval must fit tournament dates; participating teams must belong to the tournament and be distinct. | Application validation and negative API tests; existing FK/check constraints where applicable |
| DB-06/10 | Prevent overlapping match business intervals for a participating team within the same tournament, even on different courts. Cross-tournament team overlap is outside this proposed baseline pending OD-05. | Application-level team conflict validation and tests; court exclusion constraint alone is insufficient |
| DB-10 | Preserve unique tournament/team registration; enforce tournament capacity and reject duplicate member names within the same team according to the applicable team/registration rules. | Existing registration uniqueness constraint; application validation and capacity/member tests |

### Allocation policy and lifecycle

- Use half-open allocation intervals `[start_at, end_at)`; `end_at` includes the configured court buffer. Adjacent allocation intervals are allowed at the DB constraint level, subject to other business rules.
- Use the existing booking rescheduling policy as the compatibility baseline: validate the new slot, authorization, booking status and payment; no new original-start cutoff is imposed pending OD-02.
- Retain duration validation in 30-minute multiples where required by the existing scheduling rules. Do not introduce a new absolute 00/30-minute start-time restriction while OD-04 remains open.
- Preserve court locking, shared occupancy checks and PostgreSQL exclusion enforcement for match scheduling. Return conflict (409) and roll back on allocation overlap; do not leave orphaned or partially updated allocations.
- Court occupancy and team occupancy are separate invariants. Team overlap checks at application level do not by themselves establish a PostgreSQL concurrency guarantee for teams across courts.

### Sprint 3 verification targets (not executed)

- Booking–booking, booking–match in both creation orders, and match–match overlap on the same court; buffer-only overlap; adjacent allocation boundaries; inactive allocations do not block new occupancy.
- Match scheduling with incompatible sport, dates outside the tournament, invalid or identical teams, and same-team overlap within a tournament on different courts.
- Match rescheduling succeeds atomically or retains the old slot on failure; tournament cancellation releases affected active allocations.
- Duplicate registration, tournament capacity and duplicate team-member validation; relevant Sprint 1/2 booking regression.
- Verify the actual PostgreSQL migration, extension, constraint and concurrency behavior; SQLite tests cannot establish the exclusion-constraint guarantee. Record actual results and commit SHA only after execution.

## Known gaps to review
Status values are application strings, not verified as database enum/check constraints in 0002. The DB does not enforce consistency between allocation court and referenced booking/match court by a composite FK. Application logic and regression tests should protect that relationship; propose DB hardening only after team approval. Never edit an already-applied revision solely to hide history; create a new migration if an approved schema change is needed.

## Evidence
Use [read-only SQL checks](../docs/sdd/DB_VERIFICATION.sql) and the [PostgreSQL concurrency runbook](../docs/sdd/POSTGRES_VERIFICATION.md). No live DB results are included. Sprint 3 targets above are not test results; record evidence after integration and review.
