# Limitations and Deployment Considerations

## 1. Intended scope

DatSan is an **educational full-stack demonstration**. It implements court discovery and booking, facility management, simulated payment states, in-app notifications, team registration, tournament scheduling, standings, and basic administration. The seeded courts and users are fictional and must not be presented as verified commercial venues.

## 2. Current functional limitations

| Area | Limitation |
| --- | --- |
| Payments | No payment gateway, banking verification, real-money transfer, or automatic refund; payment status is manually simulated |
| Court inventory | No verification that demo venues exist or that an account has permission to represent a real facility |
| Accounts | No email verification, password reset, multi-factor authentication, or public organizer/admin enrollment |
| Notifications | In-app database notifications only; no email, SMS, or push delivery |
| Location and media | No map-based discovery, geolocation matching, or court photo upload workflow |
| Teams | Members are stored as names; there is no invitation/acceptance system or captain transfer |
| Tournaments | Single round-robin and power-of-two knockout only; no group stage, seeding, or complex bracket management |
| Availability | A single daily opening interval per weekday; bookings do not cross midnight |
| Security | JWT is stored client-side; no refresh-token rotation, secure HttpOnly session cookies, rate limiting, or comprehensive audit log |
| Verification | Full browser acceptance, real PostgreSQL concurrency, performance, and security testing require further evidence |

## 3. Security and operational risks

- The sample `.env.example` contains **development-only** credentials. Replace them before any shared or public deployment.
- Never commit `.env`, database dumps containing private data, access tokens, or secret keys to the repository.
- Do not expose the PostgreSQL port publicly. Docker Compose binds the development database to `127.0.0.1` by default.
- Protect administrative endpoints and enforce role/ownership checks server-side; client-side navigation restrictions are not sufficient.
- Implement HTTPS/TLS, rate limiting, account recovery, monitoring, dependency scanning, and backup/restore procedures before a real deployment.
- Do not treat the admin dashboard's simulated paid amount as revenue.

## 4. Suggested production-readiness plan

1. **Identity and secrets:** create a secure admin provisioning process; remove demo accounts; use a strong `JWT_SECRET`, secret manager, secure sessions, MFA, and account recovery.
2. **Payments:** integrate a supported payment provider with signed webhooks, idempotency, reconciliation, and audited refunds.
3. **Infrastructure:** deploy backend behind HTTPS; use a managed PostgreSQL service or secured private database; configure backups, monitoring, and recovery tests.
4. **Data governance:** obtain real facility-owner authorization; define privacy, retention, and consent policies; validate addresses and pricing.
5. **Reliability:** add PostgreSQL concurrency tests to CI, browser end-to-end tests, load tests, security scanning, and structured audit logs.
6. **Deployment controls:** use environment-specific settings, controlled migrations, rollback procedures, and a staging environment before production.

## 5. Local development notes

The Docker Compose project uses a named PostgreSQL volume. `docker compose down` stops/removes containers but retains the data volume; `docker compose down -v` removes the project volume and may permanently delete local database contents.

For local testing, each contributor's Docker host normally has a **separate** PostgreSQL volume. Shared live data requires an explicitly configured common database server; GitHub source synchronization alone does not synchronize databases.

## 6. Status statement for academic submission

The repository is a functional demonstration source tree with a documented test baseline. It is **not production-ready**, and no claims of real payment processing, verified venue availability, or completed security certification should be made.
