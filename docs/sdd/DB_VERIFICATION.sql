-- Read-only PostgreSQL checks; run on a migrated disposable demo database.
SELECT version_num FROM alembic_version;
SELECT extname FROM pg_extension WHERE extname = 'btree_gist';
-- Inspect both CHECKs on each table and the active GiST exclusion.
-- Alembic naming conventions can prefix CHECK names. Verify definitions and validation.
SELECT conrelid::regclass AS table_name, contype, conname, convalidated,
       pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE conrelid IN ('bookings'::regclass, 'court_allocations'::regclass)
  AND contype IN ('c', 'x')
ORDER BY table_name, contype, conname;

-- Expected zero: active same-court overlap.
SELECT a.id AS allocation_a, b.id AS allocation_b, a.court_id
FROM court_allocations a JOIN court_allocations b
ON a.court_id=b.court_id AND a.id<b.id
WHERE a.active AND b.active AND a.start_at<b.end_at AND b.start_at<a.end_at;
-- Expected zero: invalid source or period.
SELECT id FROM court_allocations
WHERE (booking_id IS NULL)=(match_id IS NULL) OR start_at>=end_at;
-- Expected zero: source court mismatch.
SELECT a.id FROM court_allocations a JOIN bookings b ON b.id=a.booking_id WHERE a.court_id<>b.court_id;
SELECT a.id FROM court_allocations a JOIN matches m ON m.id=a.match_id WHERE a.court_id IS DISTINCT FROM m.court_id;
-- Expected zero: active allocation for rejected/cancelled booking.
SELECT b.id FROM bookings b JOIN court_allocations a ON a.booking_id=b.id
WHERE b.status IN ('REJECTED','CANCELLED') AND a.active;
-- Expected zero: booking without payment or allocation (application invariant).
SELECT b.id FROM bookings b LEFT JOIN payments p ON p.booking_id=b.id LEFT JOIN court_allocations a ON a.booking_id=b.id WHERE p.id IS NULL OR a.id IS NULL;
-- Inspect actual demo rows; not a proof of concurrent behavior by itself.
SELECT b.id,b.court_id,b.status,p.status AS payment_status,a.start_at,a.end_at,a.active
FROM bookings b LEFT JOIN payments p ON p.booking_id=b.id LEFT JOIN court_allocations a ON a.booking_id=b.id ORDER BY b.id DESC LIMIT 30;

-- Raise on violations even when a CI runner does not inspect the printed rows.
-- Use psql -v ON_ERROR_STOP=1. These assertions leave the database untouched.
DO $$
BEGIN
  IF (SELECT array_agg(version_num::text) FROM alembic_version)
      IS DISTINCT FROM ARRAY['0002_complete'] THEN
    RAISE EXCEPTION 'Unexpected migration head';
  END IF;
  IF NOT EXISTS (SELECT FROM pg_extension WHERE extname = 'btree_gist')
     OR NOT EXISTS (
       SELECT FROM pg_constraint
       WHERE conrelid = 'court_allocations'::regclass AND contype = 'x' AND convalidated
         AND conname = 'no_active_allocation_overlap'
         AND pg_get_constraintdef(oid) LIKE 'EXCLUDE USING gist%court_id WITH =%tstzrange%WITH &&%WHERE%active%'
     ) THEN
    RAISE EXCEPTION 'Missing btree_gist or active court exclusion';
  END IF;
  IF EXISTS (
    -- PostgreSQL truncates long names. Check the validated predicates instead.
    SELECT FROM (VALUES ('bookings', '%start_at < end_at%'), ('bookings', '%total_amount >= (0)::numeric%'),
                        ('court_allocations', '%start_at < end_at%'),
                        ('court_allocations', '%booking_id IS NOT NULL%<>%match_id IS NOT NULL%')) expected(rel, pattern)
    WHERE NOT EXISTS (SELECT FROM pg_constraint
                      WHERE conrelid = expected.rel::regclass AND contype = 'c' AND convalidated
                        AND pg_get_constraintdef(oid) LIKE pattern)
  ) THEN
    RAISE EXCEPTION 'Missing booking or allocation CHECK';
  END IF;
  IF EXISTS (SELECT FROM court_allocations a JOIN court_allocations b
             ON a.court_id=b.court_id AND a.id<b.id
             WHERE a.active AND b.active AND a.start_at<b.end_at AND b.start_at<a.end_at) THEN
    RAISE EXCEPTION 'Overlapping active allocations';
  END IF;
  IF EXISTS (
    SELECT FROM court_allocations a
    LEFT JOIN bookings b ON b.id=a.booking_id LEFT JOIN matches m ON m.id=a.match_id
    WHERE (a.booking_id IS NULL)=(a.match_id IS NULL) OR a.start_at>=a.end_at
       OR a.court_id IS DISTINCT FROM coalesce(b.court_id,m.court_id)
       OR (b.status IN ('REJECTED','CANCELLED') AND a.active)
  ) OR EXISTS (
    SELECT FROM bookings b LEFT JOIN payments p ON p.booking_id=b.id
    LEFT JOIN court_allocations a ON a.booking_id=b.id
    WHERE p.id IS NULL OR a.id IS NULL OR p.amount<>b.total_amount
  ) THEN
    RAISE EXCEPTION 'Invalid allocation, missing booking dependency or inconsistent payment';
  END IF;
END $$;
