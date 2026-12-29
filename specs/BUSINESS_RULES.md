# Business rules — local demo · 2026-12-29

| ID | Rule | Related use cases |
|---|---|---|
| RULE-001 | Public registration permits PLAYER and OWNER only; privileged accounts require controlled provisioning. Normalize email; prevent duplicates. | UC-001, UC-002 |
| RULE-002 | Backend validates JWT, active account and role; court and booking ownership are checked independently of UI guards. | UC-002, UC-004, UC-008, UC-009, UC-010 |
| RULE-003 | Discovery lists active courts associated with active sports. A locked sport permits informational detail only, offers no slots and blocks new reservations even by ID until unlocked (revised OD-08). Existing bookings and tournaments retain their policies. Only the owning owner or Admin may edit a court. | UC-003, UC-004, UC-006, UC-007 |
| RULE-004 | Weekly hours have one interval per weekday; start precedes end. Maintenance temporarily blocks slots. | UC-005, UC-006 |
| RULE-005 | Start/end must include timezone and fall on the same Vietnam-local day in the future. Duration must be positive, meet the court minimum, be an exact multiple of 30 minutes and never exceed 4 hours. API starts may be off-grid (OD-04). | UC-007, UC-009, UC-014 |
| RULE-006 | Active court, opening hours, maintenance and active allocations must be checked before allocation. Hours and maintenance apply to playing time. Occupancy and owner edits protect buffered allocations. Adjacent half-open intervals may touch (OD-03). | UC-006, UC-007, UC-009, UC-014 |
| RULE-007 | Creation holds the slot at PENDING without expiry (OD-01), creates UNPAID payment and sends owner notification atomically. PostgreSQL prevents overlapping active allocations for a court. | UC-007 |
| RULE-008 | Only owning owner/admin approve or reject a pending request. Rejection and cancellation release its allocation. | UC-008, UC-009 |
| RULE-009 | Cancellation is allowed for PENDING/CONFIRMED before start by authorized parties. A submitted/paid marker becomes REFUND_REVIEW; no automatic refund. | UC-009 |
| RULE-010 | Reschedule by booking player/admin, only PENDING/CONFIRMED with UNPAID payment; new slot validated, price recalculated, state PENDING and owner notified. The original start does not limit rescheduling (OD-02). | UC-009 |
| RULE-011 | Fee is hourly rate × duration in hours, rounded to two decimal places. Buffer consumes occupancy but is not added to charge. | UC-007, UC-009 |
| RULE-012 | The backend assigns a stable payment reference. Only booking player/admin may submit or resubmit the same code for CONFIRMED booking with UNPAID/SUBMITTED; owning owner/admin confirms only SUBMITTED. No real payment. | UC-010 |
| RULE-013 | Notifications and total unread count are private to recipient; marking another user's notification returns 404. | UC-011 |
| RULE-014 | Team captain/admin manages roster; duplicate name (case-insensitive check) refused; app limit 40 members. | UC-012 |
| RULE-015 | Only OPEN tournaments accept pending registration; no duplicate team; pending+approved count against capacity. Organizer/admin reviews pending entries. | UC-013 |
| RULE-016 | Fixtures use approved teams only; one generation while OPEN; round robin pairs each team once, knockout requires power-of-two team count. | UC-014 |
| RULE-017 | Match scheduling checks sport, tournament dates, availability and overlapping teams within the same tournament. The team check covers SCHEDULED playing times across courts. Court occupancy applies across tournaments and to bookings (OD-05). | UC-014 |
| RULE-018 | Knockout scores cannot tie; all matches in round must finish before next round. Round robin standings sort points, goal difference, goals for, name. | UC-015 |
| RULE-019 | Only Admin can manage the catalog, delete unreferenced sports and create sports inline when adding a court. Admin can manage accounts; cannot deactivate current admin account. | UC-016, UC-017 |

See the [decision register](OPEN_DECISIONS.md) for policy boundaries and evidence. Keep IDs stable when revising specifications and tests.
