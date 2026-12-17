# Database Design and Entity-Relationship Diagram

## 1. Database overview

DatSan uses **PostgreSQL 16** with SQLAlchemy ORM and Alembic migrations. The current application contains 14 domain tables. Database changes are defined in `backend/alembic/versions/0001_initial.py` and `0002_complete.py`.

```mermaid
erDiagram
 USERS ||--o{ COURTS : owns
 SPORTS ||--o{ COURTS : classifies
 COURTS ||--o{ OPERATING_HOURS : opens
 COURTS ||--o{ MAINTENANCE_WINDOWS : closes
 COURTS ||--o{ BOOKINGS : reserved
 USERS ||--o{ BOOKINGS : requests
 BOOKINGS ||--o| PAYMENTS : demo_payment
 USERS ||--o{ NOTIFICATIONS : receives
 COURTS ||--o{ COURT_ALLOCATIONS : occupies
 BOOKINGS o|--o| COURT_ALLOCATIONS : booking_source
 MATCHES o|--o| COURT_ALLOCATIONS : match_source
 USERS ||--o{ TEAMS : captains
 TEAMS ||--o{ TEAM_MEMBERS : includes
 USERS ||--o{ TOURNAMENTS : organizes
 SPORTS ||--o{ TOURNAMENTS : sport
 TOURNAMENTS ||--o{ TOURNAMENT_REGISTRATIONS : accepts
 TEAMS ||--o{ TOURNAMENT_REGISTRATIONS : applies
 TOURNAMENTS ||--o{ MATCHES : contains
 TEAMS ||--o{ MATCHES : home
 TEAMS ||--o{ MATCHES : away
 COURTS o|--o{ MATCHES : scheduled_at
```

The two optional source relationships on COURT_ALLOCATIONS are mutually exclusive: exactly one source must exist. The application creates one payment/allocation for each successful booking; DB relationships alone allow zero dependent rows. A match may have no court before scheduling. Migration 0002 adds nine tables to the five-table foundation; `alembic_version` is metadata, not a business entity.

## 2. Table catalog

| Table | Primary responsibility | Important keys and columns |
| --- | --- | --- |
| `users` | Account identity and role | `id`, unique `email`, `password_hash`, `role`, `active` |
| `sports` | Sports catalog | `id`, unique `name`, `active` |
| `courts` | Bookable facilities | `id`, `owner_id → users`, `sport_id → sports`, `price_per_hour`, `min_duration_minutes`, `buffer_minutes`, `active` |
| `operating_hours` | Opening interval by weekday | `id`, `court_id → courts`, unique (`court_id`, `weekday`), `open_time`, `close_time` |
| `maintenance_windows` | Temporary court closures | `id`, `court_id → courts`, `start_at`, `end_at`, `reason` |
| `bookings` | Player reservations | `id`, `court_id → courts`, `player_id → users`, `start_at`, `end_at`, `status`, `total_amount NUMERIC(12,2)`, `note`, `created_at` |
| `payments` | Demo-only payment state | `id`, unique `booking_id → bookings`, `amount`, `status`, `method`, `reference`, `updated_at` |
| `notifications` | In-app messages | `id`, `user_id → users`, `title`, `message`, `read`, `created_at` |
| `teams` | Amateur teams | `id`, `captain_id → users`, `name`, `description` |
| `team_members` | Named team members | `id`, `team_id → teams`, `name`, optional `jersey_number` |
| `tournaments` | Tournament configuration | `id`, `organizer_id → users`, `sport_id → sports`, `format`, `status`, `max_teams`, `starts_at`, `ends_at`, `location` |
| `tournament_registrations` | Team applications | `id`, `tournament_id → tournaments`, `team_id → teams`, `status` |
| `matches` | Fixtures and scores | `id`, `tournament_id`, `home_team_id`, `away_team_id`, `round_number`, `status`, optional `court_id`, times and scores |
| `court_allocations` | Unified booking/match occupancy | `id`, `court_id`, individually unique nullable `booking_id`/`match_id`, `start_at`, `end_at`, `active` |

## 3. Scheduling integrity

`court_allocations` is the source of truth for occupied slots. Both a player's booking and a tournament match reserve time in this table. For PostgreSQL, migration `0002_complete` enables `btree_gist` and creates the following exclusion constraint:

```sql
ALTER TABLE court_allocations
ADD CONSTRAINT no_active_allocation_overlap
EXCLUDE USING gist (
    court_id WITH =,
    tstzrange(start_at, end_at, '[)') WITH &&
)
WHERE (active);
```

The half-open interval `[start_at, end_at)` allows adjacent bookings when the first ends exactly as the next starts. The application includes any configured court buffer in the stored allocation end time. The exclusion constraint applies only to `active = true` allocations, allowing cancelled or rejected reservations to retain their history without blocking future reservations.

The schema also enforces exactly one allocation source: `(booking_id IS NOT NULL) <> (match_id IS NOT NULL)`. The API performs validation and locks the court row before scheduling; the database constraint is the final concurrency safeguard.

## 4. Other important constraints

- Account email and sport name are unique.
- Court prices use `NUMERIC(12,2)`, not floating-point arithmetic; court price must be positive.
- `operating_hours` permits at most one interval per court and weekday; closing time must be after opening time.
- Booking, maintenance, and allocation intervals require `start_at < end_at`.
- Each booking has at most one demo payment record (`payments.booking_id` is unique).
- Each team may register for a given tournament once (`UNIQUE(tournament_id, team_id)`).
- Team member names are unique within the same team in the database.
- A match cannot reference the same team as both home and away.
- Court deletion is handled as a soft deactivation through the `active` flag to preserve relationships and history.

## 5. Time zones and lifecycle

API requests use timezone-aware ISO 8601 timestamps (for example `2026-12-02T18:00:00+07:00`). The backend normalizes instants to UTC for storage. Operating hours are interpreted in the `Asia/Ho_Chi_Minh` local time zone. Reservation requests cannot cross a local calendar day.

The backend startup script applies migrations with `alembic upgrade head` before optionally loading sample data. Do **not** delete the `0001_initial` migration just because it was created during the first development stage: `0002_complete` depends on it.

## 6. Inspecting the schema

Preserve applied revisions. On a disposable database, test migration from an empty schema and compare `alembic current` with `alembic heads`. Check foreign keys and delete actions against [ORM models](../backend/app/models.py) and [migration 0002](../backend/alembic/versions/0002_complete.py).

Use the [PostgreSQL runbook](sdd/POSTGRES_VERIFICATION.md) and [invariant queries](sdd/DB_VERIFICATION.sql) to verify the single-source and exclusion constraints, check for active overlaps and exercise concurrent requests on a free slot. Check that a failed reschedule preserves the booking, payment and allocation. Review [scheduling](../backend/app/services/scheduling.py), [bookings](../backend/app/api/bookings.py) and [courts](../backend/app/api/courts.py) alongside the [domain model](../specs/entities/ENTITY_MODEL.md).

```bash
docker compose exec db psql -U datsan -d datsan -c '\dt'
docker compose exec db psql -U datsan -d datsan -c 'SELECT COUNT(*) FROM courts;'
```

The file [POSTGRES_DEMO_QUERIES.sql](POSTGRES_DEMO_QUERIES.sql) provides additional read-only inspection queries for DBeaver.
