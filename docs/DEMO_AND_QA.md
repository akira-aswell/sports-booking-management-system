# Demonstration and Acceptance Testing

**Integrated demo, 29 December 2026.** [RUN-008](sdd/TEST_EXECUTION_LOG.md#run-008) exercised A01–A18 through Compose and Nginx. The Sprint 2 results and deferrals below describe the earlier rehearsal. Use the [decision register](../specs/OPEN_DECISIONS.md) for current policy.

<a id="refinement"></a>
## Refinement walkthrough

Keep the existing local DB separate. A QA Compose project needs a unique volume name as well as separate ports and image tags. Check the active DB, seed the disposable project, then use distinct browser sessions for Player, Owner, another Owner and Admin. See the [RUN-009 environment and results](sdd/TEST_EXECUTION_LOG.md#run-009).

1. Admin adds a sport while creating a court. Verify it becomes selected. Verify Owner has no inline creation control. Delete a different unused sport, then try the referenced sport and expect the lock suggestion.
2. Select a future slot. Lock the sport in Admin. Check search and reopen the court URL. There should be a suspension notice and no slots. Submit the older selection and try the ID via API. Expect 409 with no new records. Unlock and book on the refreshed page.
3. As Owner, start in Cần duyệt. Try the four sorts and all six filters. Check creation and rental dates. Reject one pending request, approve another. Check the two users see the same code, player name where applicable, and amount. Another owner must have no access.
4. Copy the code in both sessions. Submit as Player. Check Chờ xác nhận thanh toán as Owner, verify the payment and cancel before start. Compare CANCELLED and REFUND_REVIEW with the earlier REJECTED order. Both slots should reopen.
5. Check the unread badge at login, after focus or 30 seconds, after reading and after account change. Repeat layout checks at 360×800, 390×844, 768×1024, 1366×768 and 1920×1080. Include navigation, dialogs, forms, booking cards, codes, tabs, notifications and standings.

> **Sprint 2 scope — 01 December 2026**
>
> This document describes the demonstration and acceptance-testing procedure for the DatSân Sprint 2 candidate.
>
> Current scope includes authentication, role-based access, court discovery, court management, sport-catalogue administration, booking lifecycle, simulated payments, and notifications.
>
> Team management, tournament registration, fixture generation, match scheduling, standings, knockout progression, and the full Admin dashboard are planned for Sprint 3.
>
> The presence of tournament-related database tables does not indicate that Sprint 3 functionality has been implemented or accepted.
>
> Expected behavior must be distinguished from observed test results.

## 1. Local prerequisites and startup

Use the repository root as your working directory. Docker Engine and Docker Compose must be installed and running.

```bash
cp -n .env.example .env      # Linux/macOS: create local settings only if absent
docker compose up --build -d
docker compose ps
docker compose logs --tail=80 backend
```

### Windows PowerShell

Run the following in the repository root, including from the PowerShell terminal in VS Code. Create `.env` only if it is absent. If the line-ending check does not report `w/lf`, follow the compatibility procedure below before building.

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
git ls-files --eol backend/entrypoint.sh
```

```powershell
docker compose up --build -d
docker compose ps -a
docker compose logs --tail=80 backend
Invoke-RestMethod http://localhost:8000/api/health
```

Expected services: `db` (healthy), `backend` (Up), and `frontend` (Up). A successful image build does not establish runtime health. Confirm that the backend is not restarting, the health endpoint returns `status: ok`, and the browser loads data before continuing.

Check:

- Web application: `http://localhost:5173`
- Swagger API: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/api/health`
- PostgreSQL from a local database client: `localhost:5433` (unless `DB_HOST_PORT` is changed)

The PostgreSQL database and user are both `datsan`; read the local `POSTGRES_PASSWORD` from `.env`. Do not include secrets in screenshots or committed files.

### Windows shell-script compatibility

Shell scripts must use LF line endings. The repository includes a `.gitattributes` rule to enforce LF for `*.sh` files.

Check the local entrypoint before building:

```powershell
git ls-files --eol backend/entrypoint.sh
```

The expected working-tree format is `w/lf`.

Existing Windows checkouts may still contain CRLF or mixed line endings after pulling the new rule. If `w/crlf` or `w/mixed` appears, inspect both unstaged and staged changes and protect any local edits before normalizing. Close the script in the editor to avoid rewriting it during repair.

```powershell
git --no-pager diff -- backend/entrypoint.sh
git --no-pager diff --cached -- backend/entrypoint.sh
docker compose stop backend
```

Normalize the local script without changing its startup logic:

```powershell
$path = (Resolve-Path "backend/entrypoint.sh").Path
$content = [System.IO.File]::ReadAllText($path)
$content = $content.Replace("`r`n", "`n").Replace("`r", "`n")
[System.IO.File]::WriteAllText($path, $content, [System.Text.UTF8Encoding]::new($false))
git ls-files --eol backend/entrypoint.sh
```

If the file still reports `w/mixed`, and there are no staged or unstaged logic changes to retain, back up the file and restore it from the Git index using the LF rule:

```powershell
$backup = Join-Path $env:TEMP ("entrypoint-" + (Get-Date -Format yyyyMMddHHmmss) + ".sh")
Copy-Item backend/entrypoint.sh $backup -ErrorAction Stop
Remove-Item -LiteralPath backend/entrypoint.sh -ErrorAction Stop
git restore --worktree -- backend/entrypoint.sh
git ls-files --eol backend/entrypoint.sh
```

Once `w/lf` is confirmed, rebuild the backend:

```powershell
docker compose up --build -d --force-recreate backend
```

```powershell
docker compose ps -a
docker compose logs --tail=50 backend
Invoke-RestMethod http://localhost:8000/api/health
```

After the API is healthy, start or restart the frontend if needed. If the backend still fails, inspect the actual error rather than assuming that every startup failure is related to line endings. A local formatting-only repair does not require another PR when `.gitattributes` is already merged.

Do not delete the PostgreSQL volume to resolve shell-script formatting errors. Avoid `docker compose down -v` when preserving development data. Use `docker compose stop` to stop the stack and `docker compose up -d` to resume it.

## 2. Demo accounts

The development seed script uses password `Demo123!` for all of these fictional accounts when they are newly created. These credentials are for the local demo environment only. Existing accounts retain their stored passwords; verify the running database if login fails.

| Role | Demo email |
| --- | --- |
| Player | `player@demo.example.com` |
| Additional player | `player2@demo.example.com` |
| Additional player | `player3@demo.example.com` |
| Owner | `owner@demo.example.com` |
| Additional owner | `owner2@demo.example.com` |
| Organizer | `organizer@demo.example.com` |
| Admin | `admin@demo.example.com` |

A fresh Sprint 2 development database is seeded with 7 demo accounts, 6 sports, 12 courts, and 8 sample bookings.

Existing databases may contain additional records created during testing.

Tournament-related tables exist in the combined migration, but Sprint 2 does not seed or demonstrate the full tournament workflow.

The two Owner accounts manage different courts. Sign in with the correct court owner when demonstrating booking approval. The Sprint 2 seed assigns newly created courts as follows:

| Owner 1 — `owner@demo.example.com` | Owner 2 — `owner2@demo.example.com` |
| --- | --- |
| Sân bóng Minh Khai | Sân bóng rổ Bách Khoa |
| Cầu lông Hoàng Mai | Tennis Nguyễn Chí Thanh |
| Tennis Tây Hồ | Pickleball Long Biên |
| Pickleball Cầu Giấy | Sân bóng Thanh Xuân |
| Sân bóng Mỹ Đình | Bóng chuyền Nghĩa Tân |
| Cầu lông Trần Duy Hưng | Cầu lông Hà Đông |

Existing databases may have different ownership. Verify the actual court-to-owner mapping before reporting a missing booking:

```powershell
docker compose exec db psql -U datsan -d datsan -c "SELECT c.id AS court_id, c.name AS court_name, u.email AS owner_email FROM courts c JOIN users u ON c.owner_id = u.id ORDER BY u.email, c.id;"
```

Use the Owner's **Duyệt đơn** (booking approval) page, not the Player's **Đơn của tôi** page. Use separate browser sessions (for example, a normal and a private window) for Player and Owner. All demo participants must connect to the same running backend and database for a shared booking workflow; separate local Docker stacks do not synchronize their data.

The Organizer account is seeded but the tournament workflow is out of scope for Sprint 2. The Admin sport catalogue is in scope; the full Admin dashboard and account-deactivation workflow are deferred.

## 3. Manual end-to-end acceptance checklist

The original checklist IDs A01–A18 are preserved. They are runbook identifiers, not the formal SDD acceptance-criteria IDs. Run A01–A10 and A18 for Sprint 2; A11–A17 are retained for Sprint 3 planning, not Sprint 2 acceptance. The team reports that all Sprint 2 runbook checks passed. The status column records that confirmation; detailed execution evidence and formal acceptance-criteria mappings belong in the SDD execution log. Sprint 3 items remain out of scope.

| ID | Action | Expected behavior | Sprint | Result |
| --- | --- | --- | --- | --- |
| A01 | Open court search as a visitor | Courts load; sport/district/price/keyword filters update results | 2 | PASS |
| A02 | Open a court and choose a future date | Availability reflects opening hours, maintenance, and existing allocations | 2 | PASS |
| A03 | Sign in as Player and book a free slot | New booking is `PENDING`; slot is no longer available | 2 | PASS |
| A04 | Attempt to book the same court and time again | Second request is rejected with a conflict | 2 | PASS |
| A05 | Sign in as Owner and approve the booking | Status changes to `CONFIRMED` | 2 | PASS |
| A06 | Submit a demo payment reference as Player | Payment changes to `SUBMITTED`; no real money is transferred | 2 | PASS |
| A07 | Confirm the reference as Owner | Payment changes to `PAID` in the demo database | 2 | PASS |
| A08 | Cancel an eligible booking | Booking becomes `CANCELLED`; allocation is released; paid/submitted references require refund review | 2 | PASS |
| A09 | Create a court and adjust opening hours as Owner | Updated court appears in search; conflicting changes are rejected | 2 | PASS |
| A10 | Add a maintenance interval to a free slot | That interval becomes unavailable | 2 | PASS |
| A11 | Create a team and add members | Team and members appear in the captain's team list | 3 | DEFERRED (Sprint 3) |
| A12 | Create a tournament and register a team | Registration appears as `PENDING` | 3 | DEFERRED (Sprint 3) |
| A13 | Approve registrations and generate fixtures as Organizer | Fixture list is created from approved teams | 3 | DEFERRED (Sprint 3) |
| A14 | Schedule a match on a free compatible court | Match occupies the slot; overlapping bookings are rejected | 3 | DEFERRED (Sprint 3) |
| A15 | Record round-robin scores | Standings update according to points and goal difference | 3 | DEFERRED (Sprint 3) |
| A16 | Complete all matches in a knockout round | Next round is created; completing the final closes the tournament | 3 | DEFERRED (Sprint 3) |
| A17 | Open Admin dashboard and deactivate a test account | Totals load; deactivated account cannot use authenticated endpoints | 3 | DEFERRED (Sprint 3) |
| A18 | Review notifications after state changes | Relevant users see notifications and can mark them read | 2 | PASS |

Use a **new future date and an unoccupied court slot** for booking and concurrency tests; the demo seed already reserves several slots.

### Additional Sprint 2 checks

These supplemental runbook IDs do not replace the formal SDD test cases. Results below reflect the team’s reported completion of Sprint 2 checks.

| ID | Action | Expected behavior | Result |
| --- | --- | --- | --- |
| S2-01 | Register a test Player, sign in, sign out, and try invalid credentials | Valid credentials work; invalid credentials are rejected; public registration cannot grant Admin privileges | PASS |
| S2-02 | Compare guest, Player, Owner and Admin navigation; try unauthorized URLs and API actions | Menus and protected routes respect roles; unauthorized API actions are rejected; only Admin can manage the sport catalogue | PASS |
| S2-03 | Open a pending booking with the correct Owner and a different Owner | Correct Owner sees the booking; unrelated Owner cannot access or approve it | PASS |
| S2-04 | Reject a separate pending booking as its Owner | Status becomes `REJECTED`; allocation is released | PASS |
| S2-05 | Reschedule an eligible unpaid booking to a free future slot | Status becomes `PENDING`; original allocation is released and the new slot is reserved; conflicting changes are rejected | PASS |
| S2-06 | Check notifications as two different users, mark one read and refresh | Read status persists; each user sees only their own notifications | PASS |
| S2-07 | Check desktop, tablet and mobile widths; inspect Console and Network | Core workflows remain usable; no unexpected errors or clipping that prevents operation | PASS |
| S2-08 | Stop and restart the local Docker stack using the same volume | A newly registered test account and saved bookings remain available | PASS |

Use separate disposable bookings for cancellation, rejection and rescheduling. For an already-started booking and buffer-related edge cases, consult [open decisions](../specs/OPEN_DECISIONS.md); do not assume unresolved rules are approved requirements. A `REFUND_REVIEW` payment status is a simulated review marker, not a real refund.

### Suggested rehearsal sequence — 02 December; Sprint Review — 03 December

1. Guest searches for a court; Player signs in and selects a free future slot.
2. Player creates a pending booking; a second Player attempts the same slot and is rejected.
3. The correct Owner opens the booking approval page and approves the first booking.
4. Player submits a demo payment reference; Owner confirms it; Player checks payment status and notifications.
5. Use separate bookings to demonstrate rejection, rescheduling and cancellation, and confirm released slots.
6. Present PostgreSQL concurrency evidence and the relevant SDD acceptance criteria/test cases. Show actual limitations and unexecuted checks, not merely expected outcomes.

Suggested presenters: Khánh (scope, architecture and integration); Tuấn (API/auth/RBAC); Vinh (browser workflow); Vũ (booking/payment); Hùng (database and concurrency); Khoa (QA and traceability). Adjust to the group's agreed review format.

## 4. Backend regression tests

From the repository root, check which test files are present:

```powershell
git ls-files backend/tests
```

Use a dedicated development Python environment with the required dependencies installed. Run the Sprint 1 and Sprint 2 API suites from the backend directory:

```powershell
cd backend
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_sprint1.py tests/test_sprint2_integration.py
cd ..
```

If a required test file is missing, verify the integration PR and record the missing prerequisite as `BLOCKED` rather than claiming the full suite passed. If Python is available as `py` rather than `python`, use that launcher consistently.

The Sprint 2 candidate's two suites cover authentication, role restrictions, court search/management, maintenance, booking lifecycle, demo payments, rescheduling and notifications. The tournament and knockout suites (`test_fullstack.py`, `test_knockout.py`) are planned for the later Sprint 3 integration; do not count them as executed in this milestone.

The API fixtures use in-memory SQLite. They do **not** prove that PostgreSQL-specific exclusion constraints work under concurrency or that the browser workflows pass. Report actual test counts and failures; a suite passing does not automatically establish all SDD acceptance criteria as verified.

## 5. PostgreSQL concurrency verification

With the PostgreSQL-backed Docker stack running, confirm the API is healthy and the chosen court has a free future 60-minute interval from **18:00 to 19:00 Vietnam local time (UTC+07:00)**. The Sprint 2 verifier uses this fixed interval and requires `--date`. Choose a court that permits a 60-minute booking and has no maintenance or active-allocation conflict.

From the repository root:

```powershell
python scripts/verify_pg_concurrency.py --base http://127.0.0.1:8000/api --court 1 --workers 50 --date 2026-12-05
$LASTEXITCODE
```

Replace the example date and court ID with real available values before execution. If the script reports `Slot not available`, choose another court/date. The script logs in as a seeded Player and attempts 50 simultaneous reservations for the same one-hour interval.

The expected HTTP result is **one HTTP 201 and 49 HTTP 409** with one returned booking ID. The verifier returns exit code 0 only for this expected distribution at 50 workers. Save the actual counts, returned booking ID and console output. This alone is not enough to establish the database acceptance criterion: separately verify PostgreSQL, the migration, the exclusion constraint and the matching booking/allocation records.

Follow [PostgreSQL verification](sdd/POSTGRES_VERIFICATION.md) and [DB verification queries](sdd/DB_VERIFICATION.sql). Record evidence for UC-007-AC-03 / TC-007-03 only after both HTTP and SQL checks are complete. If Hùng has already recorded evidence on a relevant unchanged implementation, reference the actual run and its SHA; retest when affected code changes or the evidence is insufficient.

The script creates real development booking records. Never run it against production. After preserving evidence, cancel the disposable booking through an authorized application action to release the slot. Do not manually delete database records or volumes to clean up the test.

## 6. Database inspection

Use DBeaver or the following read-only checks from the repository root:

```powershell
docker compose exec backend alembic current
docker compose exec db psql -U datsan -d datsan -c "SELECT version();"
docker compose exec db psql -U datsan -d datsan -c "SELECT version_num FROM alembic_version;"
docker compose exec db psql -U datsan -d datsan -c "\dt"
docker compose exec db psql -U datsan -d datsan -c "SELECT id, name FROM courts ORDER BY id LIMIT 12;"
docker compose exec db psql -U datsan -d datsan -c "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conname = 'no_active_allocation_overlap';"
```

The planned Sprint 2 schema uses PostgreSQL 16 and migration `0002_complete`, including the shared allocation tables and the named GiST exclusion constraint. Verify the actual environment before recording the result.

The companion [PostgreSQL demo queries](POSTGRES_DEMO_QUERIES.sql) include a read-only overlap check. The [SDD database verification queries](sdd/DB_VERIFICATION.sql) provide additional invariant checks. Exception queries should return zero rows; a zero-row result on an empty database is insufficient. Constraint inspection queries should show the expected definitions rather than return zero rows.

Run the SDD SQL file in PowerShell (or execute it in DBeaver):

```powershell
Get-Content docs/sdd/DB_VERIFICATION.sql -Raw | docker compose exec -T db psql -v ON_ERROR_STOP=1 -U datsan -d datsan
```

For the concurrency test, match the actual returned booking ID to the active allocation, court and interval. For example, replace the example ID below before running:

```powershell
docker compose exec db psql -U datsan -d datsan -c "SELECT b.id, b.status, a.court_id, a.start_at, a.end_at, a.active FROM bookings b JOIN court_allocations a ON a.booking_id = b.id WHERE b.id = 10;"
```

## 7. Evaluation record

For a reproducible assessment, record the Git commit SHA, runner, operating system, Docker and Compose versions, PostgreSQL version, migration revision, test command, execution timestamp, actual result and supporting evidence.

```powershell
git rev-parse HEAD
docker --version
docker compose version
docker compose ps -a
Invoke-RestMethod http://localhost:8000/api/health
docker compose exec backend alembic current
```

Use the current SDD records as the authoritative locations for evidence and traceability:

- [Sprint 2 integration](sdd/SPRINT_2_INTEGRATION.md)
- [PostgreSQL verification](sdd/POSTGRES_VERIFICATION.md)
- [Test cases](sdd/TEST_CASES.md)
- [Test execution log](sdd/TEST_EXECUTION_LOG.md)
- [Traceability matrix](../specs/TRACEABILITY_MATRIX.md)
- [Open decisions](../specs/OPEN_DECISIONS.md)

Record actual runs and pending checks in the [test execution log](sdd/TEST_EXECUTION_LOG.md).

### Sprint 2 readiness handoff

**Sprint 2 readiness: PASS (team-reported).** The table summarizes rehearsal feedback. Check RUN-004 in the [execution log](sdd/TEST_EXECUTION_LOG.md) for the formal browser acceptance result.

| Area | Evidence owner | Result | Evidence reference |
| --- | --- | --- | --- |
| Docker startup, migration and API health | Khánh / Tuấn / Hùng | PASS | [Sprint 2 integration](sdd/SPRINT_2_INTEGRATION.md); [execution log](sdd/TEST_EXECUTION_LOG.md) |
| Sprint 1 and Sprint 2 API regression | Khoa / Tuấn | PASS | [Test execution log](sdd/TEST_EXECUTION_LOG.md) |
| PostgreSQL concurrency and SQL invariants | Hùng | PASS | [PostgreSQL verification](sdd/POSTGRES_VERIFICATION.md); [execution log](sdd/TEST_EXECUTION_LOG.md) |
| Booking lifecycle and demo payments | Vũ | PASS | [Test execution log](sdd/TEST_EXECUTION_LOG.md) |
| Browser acceptance, notifications and responsive UI | Vinh | PASS | [Test execution log](sdd/TEST_EXECUTION_LOG.md) |
| Formal test log and traceability | Khoa | PASS | [Traceability matrix](../specs/TRACEABILITY_MATRIX.md); [execution log](sdd/TEST_EXECUTION_LOG.md) |

During rehearsal, recheck the Windows LF fix, backend startup, correct Owner visibility and relevant UI behavior on the selected candidate. Record any regression as a new result.

Use `PASS` for an executed check that meets its acceptance criteria, `FAIL` for an executed check that does not, `BLOCKED` when a prerequisite prevents execution, and `NOT RUN` when a check has not yet been executed. Keep observed outcomes separate from expected outcomes. Leave unverified statuses unconfirmed until evidence is available; retain failures and unresolved decisions as well as successes.

For the 02 December rehearsal and 03 December Sprint Review, record the tested candidate SHA, outstanding blockers, actual results and any agreed limitations. If a critical check is blocked or fails, report it explicitly and restrict the demonstration to verified functionality. Do not declare Sprint 2 fully accepted merely because images build or a subset of API tests pass.

This runbook records the team-reported Sprint 2 readiness result: **19/19 manual and supplemental runbook checks PASS; 6/6 readiness areas PASS.** The seven Sprint 3 checklist items are deferred. These counts are runbook summary counts, not automated test totals or formal SDD acceptance-criteria coverage. No independent execution, measured HTTP counts, booking IDs, commit SHA or timestamps are asserted by this revision; consult the actual execution records for those details.
