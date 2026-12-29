# UI specification for the local demo

| Page | Actor | Required UI behavior | UC |
|---|---|---|---|
| /login, /register | Visitor | Validate fields, show server error, store login state; public role selector excludes Admin/Organizer | UC-001/002 |
| / | Public | Filters, loading, error, empty results, court detail link | UC-003 |
| /courts/:id | Public / Player | Display slot reasons. On a booking conflict, show the error, clear the selection and reload availability (NFR-06) | UC-006/007 |
| /owner | Owner/Admin | Accept positive hourly prices in increments of 0.01, including the default 150000. Manage courts, hours and maintenance. Show authorization and conflict errors | UC-004/005 |
| /bookings | Player/Admin | Mine list, booking and payment badges separately, applicable cancel/reschedule/payment actions | UC-008/009/010 |
| /owner/bookings | Owner/Admin | Review pending requests, reject/approve, verify submitted demo payments | UC-008/010 |
| /notifications | Authenticated | Private events, mark read, loading/empty/error | UC-011 |
| /teams | Authenticated | Team list and captain roster actions | UC-012 |
| /tournaments, /tournaments/:id | Public / captain | Directory, registration, fixtures and standings | UC-013/014/015 |
| /organizer | Organizer/Admin | Create tournament, decide registrations, generate/schedule/score | UC-013/014/015 |
| /admin | Admin | Catalog and full admin overview/user controls | UC-016/017 |

Do not infer an operation is authorized just because a button is hidden. The backend is the authority. See [browser acceptance](../docs/sdd/TEST_EXECUTION_LOG.md#run-008) for the integrated build. Demo payment must be labeled simulated.

## Refinement

- Show a suspension notice instead of slots or checkout on locked sports, including after a stale checkout fails.
- Owner defaults to Cần duyệt ordered by earliest rental. Offer six counted filters, four sorts and paging per [API](API_CONTRACTS.md). Show order ID, player, court, creation and rental times in Vietnam, amount, booking and payment states and a copyable code for both parties.
- Pending owner actions are Duyệt and Từ chối. Offer owner cancellation only for future confirmed orders and player cancellation for future pending or confirmed orders. Confirm destructive actions and distinguish rejection from cancellation. Keep unpaid rescheduling policy.
- Poll the private badge every 30 seconds. Refresh on login, focus and mark-read. Clear on logout. Cap at 99+ and hide zero.
- Admin can add and select a new sport during court creation and confirm deletion in the catalog. Explain invalid names and references in Vietnamese.
