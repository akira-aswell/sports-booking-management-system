-- DatSan: read-only PostgreSQL queries for local development and DBeaver.
-- Run against the 'datsan' database in the Docker PostgreSQL container.

-- 1. Number of users by role.
SELECT u.role, COUNT(*) AS user_count
FROM users AS u
GROUP BY u.role
ORDER BY u.role;

-- 2. Courts, sports, locations, and hourly prices.
SELECT c.id, c.name, s.name AS sport, c.district, c.price_per_hour, c.active
FROM courts AS c
JOIN sports AS s ON s.id = c.sport_id
ORDER BY c.id;

-- 3. Booking and simulated payment status.
SELECT b.id, c.name AS court, u.full_name AS player,
       b.start_at, b.end_at, b.status AS booking_status,
       p.status AS demo_payment_status
FROM bookings AS b
JOIN courts AS c ON c.id = b.court_id
JOIN users AS u ON u.id = b.player_id
LEFT JOIN payments AS p ON p.booking_id = b.id
ORDER BY b.id DESC;

-- 4. Unified occupancy from bookings and tournament matches.
SELECT ca.id, c.name AS court, ca.start_at, ca.end_at, ca.active,
       CASE WHEN ca.booking_id IS NOT NULL THEN 'BOOKING' ELSE 'MATCH' END AS source
FROM court_allocations AS ca
JOIN courts AS c ON c.id = ca.court_id
ORDER BY c.name, ca.start_at;

-- 5. Tournament summary and fixture counts.
SELECT t.id, t.name, t.format, t.status, COUNT(m.id) AS match_count
FROM tournaments AS t
LEFT JOIN matches AS m ON m.tournament_id = t.id
GROUP BY t.id, t.name, t.format, t.status
ORDER BY t.id;

-- 6. Active allocation overlap audit.
-- Expected result: zero rows. PostgreSQL's exclusion constraint prevents such overlaps.
SELECT a.id AS first_allocation_id,
       b.id AS second_allocation_id,
       a.court_id
FROM court_allocations AS a
JOIN court_allocations AS b
  ON a.court_id = b.court_id
 AND a.id < b.id
 AND a.active = TRUE
 AND b.active = TRUE
 AND tstzrange(a.start_at, a.end_at, '[)')
     && tstzrange(b.start_at, b.end_at, '[)');
