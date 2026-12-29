"""Explicit PostgreSQL job. All destructive probes are rolled back, including successes."""
import os

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError


@pytest.fixture(scope="module")
def pg():
    engine = create_engine(os.environ["DATABASE_URL"])
    assert engine.dialect.name == "postgresql"
    with engine.connect() as conn:
        assert conn.dialect.server_version_info[0] == 16
        database = conn.scalar(text("SELECT current_database()"))
        assert database == "datsan_test" or database.startswith("datsan_qa")
        try:
            yield conn
        finally:
            conn.rollback()
    engine.dispose()


def test_restrict_sports_and_shared_foreign_keys(pg):
    schema = inspect(pg)
    references = {(table, fk["constrained_columns"][0], fk["referred_table"], fk["options"].get("ondelete"))
                  for table in schema.get_table_names() for fk in schema.get_foreign_keys(table)}
    assert {fk for fk in references if fk[2] == "sports"} == {
        ("courts", "sport_id", "sports", "RESTRICT"),
        ("tournaments", "sport_id", "sports", "RESTRICT"),
    }
    assert {("court_allocations", "court_id", "courts", "RESTRICT"),
            ("court_allocations", "booking_id", "bookings", "CASCADE"),
            ("court_allocations", "match_id", "matches", "CASCADE"),
            ("payments", "booking_id", "bookings", "CASCADE")} <= references


@pytest.mark.parametrize(("assignment", "state"), [
    ("court_id=-1", "23503"), ("end_at=start_at", "23514"),
    ("booking_id=NULL, match_id=NULL", "23514"),
])
def test_enforced_constraints(pg, assignment, state):
    with pytest.raises(IntegrityError) as caught, pg.begin_nested():
        pg.execute(text(f"UPDATE court_allocations SET {assignment} WHERE id=(SELECT min(id) FROM court_allocations)"))
    assert caught.value.orig.sqlstate == state


@pytest.mark.parametrize(("first", "second"), [
    ("booking", "booking"), ("booking", "match"), ("match", "booking"), ("match", "match"),
])
def test_exclusion_by_source(pg, first, second):
    # Exercise the migrated constraint directly, independently of API prechecks.
    def ids(kind):
        return pg.scalars(text(f"SELECT id FROM court_allocations WHERE active AND {kind}_id IS NOT NULL ORDER BY id LIMIT 2")).all()

    target, moved = ids(first)[0], ids(second)[1]
    sql = text("""
        UPDATE court_allocations moved
        SET court_id=target.court_id, start_at=target.start_at, end_at=target.end_at, active=:active
        FROM court_allocations target WHERE target.id=:target AND moved.id=:moved
    """)
    params = {"target": target, "moved": moved}
    with pytest.raises(IntegrityError) as caught, pg.begin_nested():
        pg.execute(sql, {**params, "active": True})
    assert caught.value.orig.sqlstate == "23P01"
    assert caught.value.orig.diag.constraint_name == "no_active_allocation_overlap"
    savepoint = pg.begin_nested()
    try:
        assert pg.execute(sql, {**params, "active": False}).rowcount == 1
    finally:
        savepoint.rollback()
