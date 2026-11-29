# Database Design and Entity-Relationship Diagram

## 1. Database overview

DatSan uses **PostgreSQL 16** with SQLAlchemy ORM and Alembic migrations. The current application contains 14 domain tables. Database changes are defined in `backend/alembic/versions/0001_initial.py` and `0002_complete.py`.

```mermaid
erDiagram
  USERS ||--o{ COURTS : owns
  SPORTS ||--o{ COURTS : categorizes
  COURTS ||--o{ OPERATING_HOURS : defines
  COURTS ||--o{ MAINTENANCE_WINDOWS : has
  USERS ||--o{ BOOKINGS : places
  COURTS ||--o{ BOOKINGS : receives
  BOOKINGS ||--|| PAYMENTS : has
  USERS ||--o{ NOTIFICATIONS : receives
  USERS ||--o{ TEAMS : captains
  TEAMS ||--o{ TEAM_MEMBERS : contains
  USERS ||--o{ TOURNAMENTS : organizes
  SPORTS ||--o{ TOURNAMENTS : categorizes
  TOURNAMENTS ||--o{ TOURNAMENT_REGISTRATIONS : accepts
  TEAMS ||--o{ TOURNAMENT_REGISTRATIONS : submits
  TOURNAMENTS ||--o{ MATCHES : contains
  TEAMS ||--o{ MATCHES : competes
  COURTS ||--o{ MATCHES : hosts
  COURTS ||--o{ COURT_ALLOCATIONS : reserves
  BOOKINGS ||--o| COURT_ALLOCATIONS : allocates
  MATCHES ||--o| COURT_ALLOCATIONS : allocates
```

`MATCHES` references a home team and an away team; both foreign keys point to `TEAMS`. `COURT_ALLOCATIONS` has either a `booking_id` **or** a `match_id`, never both.

## 2. Table catalog

| Table | Primary responsibility | Important keys and columns |
| --- | --- | --- |
| `users` | Account identity and role | `id`, unique `email`, `password_hash`, `role`, `active` |
| `sports` | Sports catalog | `id`, unique `name`, `active` |
| `courts` | Bookable facilities | `id`, `owner_id → users`, `sport_id → sports`, `price_per_hour`, `min_duration_minutes`, `buffer_minutes`, `active` |
| `operating_hours` | Opening interval by weekday | `id`, `court_id → courts`, unique (`court_id`, `weekday`), `open_time`, `close_time` |
| `maintenance_windows` | Temporary court closures | `id`, `court_id → courts`, `start_at`, `end_at` |
| `bookings` | Player reservations | `id`, `court_id → courts`, `player_id → users`, `start_at`, `end_at`, `status`, `total_amount` |
| `payments` | Demo-only payment state | `id`, unique `booking_id → bookings`, `amount`, `status`, `reference` |
| `notifications` | In-app messages | `id`, `user_id → users`, `title`, `message`, `read` |
| `teams` | Amateur teams | `id`, `captain_id → users`, `name` |
| `team_members` | Named team members | `id`, `team_id → teams`, `name`, `jersey_number` |
| `tournaments` | Tournament configuration | `id`, `organizer_id → users`, `sport_id → sports`, `format`, `status`, `starts_at`, `ends_at` |
| `tournament_registrations` | Team applications | `id`, `tournament_id → tournaments`, `team_id → teams`, `status` |
| `matches` | Fixtures and scores | `id`, `tournament_id`, `home_team_id`, `away_team_id`, optional `court_id`, scores, status |
| `court_allocations` | Unified booking/match occupancy | `id`, `court_id`, nullable `booking_id`/`match_id`, `start_at`, `end_at`, `active` |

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

```bash
docker compose exec db psql -U datsan -d datsan -c '\dt'
docker compose exec db psql -U datsan -d datsan -c 'SELECT COUNT(*) FROM courts;'
```

The file [POSTGRES_DEMO_QUERIES.sql](POSTGRES_DEMO_QUERIES.sql) provides additional read-only inspection queries for DBeaver.
