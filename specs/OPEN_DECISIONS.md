# Open decisions and discrepancies

All entries OPEN until agreed; no fake approvals. If actual behavior differs from desired requirements, record a change request, update UC/AC, then modify code/tests.

For Sprint 3 planning, the recommendations below define proposed compatibility choices and review questions, not verified Sprint 3 behavior. Preserve existing booking semantics unless an explicit policy change is approved. See `DATABASE_RULES.md` for tournament allocation and verification targets.

| ID | Observation / question | Recommended review | Owner |
|---|---|---|---|
| OD-01 | PENDING holds a slot indefinitely in inspected code; no expiry endpoint | Proposed baseline: retain existing PENDING hold behavior for MVP; expiry remains a separate policy decision | Vũ / Khoa |
| OD-02 | Reschedule validates new future start but not explicitly the original start | Proposed baseline: retain new-slot, status, payment and permission validation without introducing an original-start cutoff; decide separately whether to prohibit rescheduling after the original start | Vũ / Hùng |
| OD-03 | Opening-hour and maintenance checks use business end, whereas allocations include buffer | Proposed baseline: validate business interval against opening hours/maintenance and buffered allocation against court occupancy for booking and match. Review consistency with availability and opening-hour/maintenance edits; decide separately whether buffer must also fit those limits | Hùng / Vũ |
| OD-04 | Availability grid advances by 30 minutes; booking duration is validated but no explicit start-grid alignment in service | Proposed baseline: keep existing duration validation and availability grid; do not add an absolute 00/30-minute start restriction for booking or match without approval. Review grid alignment and opening-hour offsets | Hùng / Vinh |
| OD-05 | Shared allocation is intended to prevent court overlaps; team conflict scope for Sprint 3 requires explicit review | Proposed target: reject overlapping match business intervals for the same team within one tournament, including across courts; confirm whether cross-tournament conflicts should also be blocked | Tuấn |
| OD-06 | Fullstack main.py and App.tsx import Sprint 3 modules | Preserve an explicit Sprint 2 baseline; plan Sprint 3 router/page integration and verify actual branch, dependencies and runnability before review | Khánh / Tuấn / Vinh |
| OD-07 | Booking status is independent of payment; no auto-completion or real refund | Proposed baseline: retain independent booking/payment lifecycle and demo payment scope; confirm no auto-completion or real refund requirements | Khoa / Vũ |
| OD-08 | Current source checks active court on booking; search also filters active sport | Decide whether inactive sport should prevent direct detail/booking; test expected policy | Khánh / Vũ |
| OD-09 | Team's real repo and runtime not available to this package author | Verify Sprint 3 imports, actual revision, route list, test and browser results after integration; record observed evidence only | Khánh |

## Sprint 3 review priorities

| ID | Review / acceptance target | Status |
|---|---|---|
| OD-02 | Confirm whether an original-start cutoff is required. Until approved, preserve the existing reschedule validation; verify failed rescheduling leaves booking/allocation unchanged. | OPEN |
| OD-03 | Confirm business interval versus buffered allocation semantics; review booking, match, availability and owner edits for closing-time and maintenance boundary cases. Do not silently change policy to require buffer inside opening hours. | OPEN |
| OD-04 | Distinguish duration validation from start-grid alignment; review off-grid starts, opening-hour offsets and consistent availability/API behavior. No new fixed start-grid requirement is assumed. | OPEN |
| OD-05 | Verify court conflicts and same-team conflicts within a tournament separately; determine whether cross-tournament overlap needs a separate rule and concurrency strategy. | OPEN |
| OD-06/09 | Verify integration branch, routes, migration and regression evidence after implementation. | OPEN |

The compatibility choices above are recommendations for the Sprint 3 target, not approvals. If a different policy is approved, update affected rules, UC/AC, code and tests together. Record selected policy, rationale, date and actual approver in `docs/sdd/REVIEW_LOG.md` after discussion. Do not backdate.
