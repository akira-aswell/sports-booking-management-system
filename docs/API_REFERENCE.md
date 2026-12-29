# REST API Reference
**Sprint scope:** This document describes the complete target API of the DatSan project.

- **Sprint 2:** Authentication, sports, courts, availability, bookings, simulated payments, notifications and service health.
- **Sprint 3:** Teams, tournaments, fixtures, match scheduling, results, standings and dedicated Admin endpoints.

Sprint 3 endpoints are not enabled in the Sprint 2 integration candidate. Refer to the running Swagger/OpenAPI documentation for currently available endpoints. API descriptions are specifications, not evidence of successful testing.

## 1. General conventions

- **Base URL (local):** `http://localhost:8000/api`
- **Interactive OpenAPI documentation:** `http://localhost:8000/docs`
- **Transport:** JSON over HTTP; protected endpoints use `Authorization: Bearer <JWT>`.
- **Public registration:** `PLAYER` and `OWNER` roles only.
- **Time values:** timezone-aware ISO 8601 timestamps; use `+07:00` for local Vietnam time when applicable.
- **Authoritative request/response contracts:** `backend/app/schemas.py` and the running OpenAPI specification.

## 2. Authentication and sports

| Method | Endpoint | Access | Purpose |
| --- | --- | --- | --- |
| POST | `/auth/register` | Public | Register as player or owner |
| POST | `/auth/login` | Public | Obtain JWT and current user |
| GET | `/auth/me` | Authenticated | Read current account |
| GET | `/sports` | Public | List active sports |
| GET | `/sports/admin` | Admin | List sports including inactive entries |
| POST | `/sports` | Admin | Add a sport |
| PATCH | `/sports/{sport_id}` | Admin | Update a sport or its active flag |

Example login request:

```json
{
  "email": "player@demo.example.com",
  "password": "Demo123!"
}
```

The login response includes an `access_token`, a `token_type` of `bearer`, and a `user` object. Demo credentials are for local development only.

## 3. Courts and availability

| Method | Endpoint | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/courts` | Public | Search/filter courts; supports `q`, `sport_id`, `district`, `min_price`, `max_price`, `limit`, `offset` |
| GET | `/courts/mine` | Owner, Admin | List courts owned by the current owner (Admin: all) |
| GET | `/courts/{court_id}` | Public | Court details, hours, maintenance |
| POST | `/courts` | Owner, Admin | Create court; default opening hours are 06:00–22:00 |
| PATCH | `/courts/{court_id}` | Owning owner, Admin | Update details or deactivate a court |
| PUT | `/courts/{court_id}/hours` | Owning owner, Admin | Replace weekly opening-hour entries |
| POST | `/courts/{court_id}/maintenance` | Owning owner, Admin | Add a maintenance window |
| DELETE | `/courts/{court_id}/maintenance/{maintenance_id}` | Owning owner, Admin | Remove a maintenance window |
| GET | `/courts/{court_id}/availability` | Public | Return slots for `date=YYYY-MM-DD`, optional `duration_minutes` |

Availability responses include `court_id`, `date`, `duration_minutes`, and `slots`, where each slot includes its start/end times, availability flag, and an optional reason.

## 4. Booking lifecycle and demo payments

| Method | Endpoint | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/bookings?scope=mine` | Authenticated | Current user's bookings |
| GET | `/bookings?scope=owner` | Owner, Admin | Bookings for owned courts (Admin: all) |
| GET | `/bookings?scope=all` | Admin | All bookings |
| POST | `/bookings` | Player, Admin | Create a `PENDING` reservation and reserve its slot |
| GET | `/bookings/{booking_id}` | Player, owning owner, Admin | Booking details |
| POST | `/bookings/{booking_id}/approve` | Owning owner, Admin | Approve pending booking |
| POST | `/bookings/{booking_id}/reject` | Owning owner, Admin | Reject pending booking and release slot |
| POST | `/bookings/{booking_id}/cancel` | Authorized booking party, Admin | Cancel eligible future booking |
| POST | `/bookings/{booking_id}/reschedule` | Booking player, Admin | Move eligible booking and request approval again |
| POST | `/bookings/{booking_id}/payment-submit` | Booking player, Admin | Submit simulated transfer reference |
| POST | `/bookings/{booking_id}/payment-confirm` | Owning owner, Admin | Mark simulated payment as verified |

Example create-booking body (choose a free future slot):

```json
{
  "court_id": 1,
  "start_at": "2026-12-02T18:00:00+07:00",
  "end_at": "2026-12-02T19:00:00+07:00",
  "note": "Friendly match"
}
```

Successful creation returns HTTP `201` with status `PENDING`. If another active allocation overlaps, the API returns HTTP `409`.

Example reschedule body:

```json
{
  "start_at": "2026-12-03T18:00:00+07:00",
  "end_at": "2026-12-03T19:00:00+07:00"
}
```

Example **simulated** payment submission:

```json
{ "reference": "DEMO-TRANSFER-001" }
```

**Payment status:** `UNPAID` → `SUBMITTED` → `PAID`; cancellation after a submitted/paid reference may result in `REFUND_REVIEW`. These states do not imply a real financial transaction.

## 5. Teams and tournaments

| Method | Endpoint | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/teams` | Authenticated | List teams captained by the current user (Admin: all) |
| POST | `/teams` | Authenticated | Create a team |
| GET | `/teams/{team_id}` | Team captain, Admin | Team details |
| POST | `/teams/{team_id}/members` | Team captain, Admin | Return the team with the new member and assigned ID in `members` |
| DELETE | `/teams/{team_id}/members/{member_id}` | Team captain, Admin | Remove team member |
| GET | `/tournaments` | Public | List tournaments |
| POST | `/tournaments` | Organizer, Admin | Create tournament |
| GET | `/tournaments/{id}` | Public | Tournament details |
| PATCH | `/tournaments/{id}/status` | Owning organizer, Admin | Change status subject to lifecycle rules |
| GET | `/tournaments/{id}/registrations` | Public | List team applications |
| POST | `/tournaments/{id}/register` | Team captain, Admin | Apply with `{ "team_id": 1 }` |
| POST | `/tournaments/{id}/registrations/{registration_id}/approve` | Owning organizer, Admin | Approve application |
| POST | `/tournaments/{id}/registrations/{registration_id}/reject` | Owning organizer, Admin | Reject application |
| POST | `/tournaments/{id}/generate-fixtures` | Owning organizer, Admin | Generate round-robin or knockout fixtures |
| GET | `/tournaments/{id}/matches` | Public | List fixtures, schedules, and results |
| POST | `/tournaments/{id}/matches/{match_id}/schedule` | Owning organizer, Admin | Assign court and interval. Return the current court ID and name |
| POST | `/tournaments/{id}/matches/{match_id}/score` | Owning organizer, Admin | Submit match score |
| GET | `/tournaments/{id}/standings` | Public | View calculated standings |

Tournament formats: `ROUND_ROBIN` and `KNOCKOUT`. The knockout format requires a power-of-two number of approved teams. Fixtures are initially unscheduled; an organizer assigns a compatible court and a free time slot separately.

## 6. Notifications and administration

| Method | Endpoint | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/notifications` | Authenticated | Current user's notifications |
| POST | `/notifications/{notification_id}/read` | Notification owner | Mark one notification read |
| GET | `/admin/overview` | Admin | Basic system totals and demo paid amount |
| GET | `/admin/users` | Admin | List users |
| PATCH | `/admin/users/{user_id}/active` | Admin | Enable/disable a user; cannot deactivate own current admin account |
| GET | `/health` | Public | Service health response |

## 7. HTTP status conventions

| Code | Typical meaning |
| --- | --- |
| `200` | Successful read or update |
| `201` | Resource created |
| `204` | Successful delete with no response body |
| `401` | Missing/invalid authentication |
| `403` | Insufficient role or ownership permissions |
| `404` | Requested resource not found |
| `409` | Business-state or scheduling conflict |
| `422` | Validation failure |

**Note:** This file is a curated summary. For exact field-level contracts, validation ranges, and generated examples, use the running Swagger/OpenAPI documentation.
