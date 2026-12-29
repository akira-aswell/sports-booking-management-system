"""Regression for agreed booking, roster and shared scheduling decisions."""
from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import func, select

from app.db.session import get_db
from app.models import Booking, CourtAllocation, Notification, Payment

from app.api import bookings
from app.services import scheduling


@pytest.fixture
def start():
    return (datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")) + timedelta(days=10)).replace(
        hour=8, minute=15, second=0, microsecond=0
    )


def interval(start, minutes=60):
    return {"start_at": start.isoformat(), "end_at": (start + timedelta(minutes=minutes)).isoformat()}


def post(client, path, headers, data, status=200):
    response = client.post("/api" + path, headers=headers, json=data)
    assert response.status_code == status, response.text
    return response.json()


def test_roster_response_and_conflicts(client, auth):
    """TC-012-01 through TC-012-04."""
    captain = auth("player@tests.example.com")
    team = post(client, "/teams", captain, {"name": "Atlas"}, 201)
    path = f"/teams/{team['id']}"
    members = path + "/members"
    body = {"name": "Linh", "jersey_number": 7}
    result = post(client, members, captain, body)
    assert len(result["members"]) == 1
    member = result["members"][0]
    assert member["id"] > 0 and member == {**body, "id": member["id"]}
    assert result == client.get("/api" + path, headers=captain).json()
    post(client, members, captain, {"name": "LINH"}, 409)
    post(client, members, auth(), {"name": "Other"}, 403)
    for index in range(1, 40):
        result = post(client, members, captain, {"name": f"Member {index}"})
    assert len(result["members"]) == 40 and member in result["members"]
    post(client, members, captain, {"name": "Extra"}, 409)
    assert len(client.get("/api" + path, headers=captain).json()["members"]) == 40


def test_off_grid_duration_and_inactive_sport(client, auth, court_payload, start):
    """OD-04/08, TC-003-04, TC-007-04/06 and TC-016-03."""
    owner, admin, player = auth(), auth("admin@tests.example.com"), auth("player@tests.example.com")
    cid = post(client, "/courts", owner, court_payload, 201)["id"]
    path = f"/api/courts/{cid}"
    hours = [{"weekday": start.weekday(), "open_time": "06:15", "close_time": "22:00"}]
    assert client.put(path + "/hours", headers=owner, json=hours).status_code == 200
    assert client.patch("/api/sports/1", headers=admin, json={"active": False}).status_code == 200
    assert client.get("/api/courts").json()["total"] == 0
    assert 1 not in [s["id"] for s in client.get("/api/sports").json()]
    assert client.get(path).status_code == 200
    assert client.get(path).json()["sport"]["active"] is False
    suspended = client.get(path + "/availability", params={"date": str(start.date())})
    assert suspended.status_code == 200 and suspended.json()["slots"] == []
    assert suspended.json()["sport_active"] is False
    assert client.patch("/api/sports/1", headers=admin, json={"active": True}).status_code == 200
    slots = client.get(path + "/availability", params={"date": str(start.date())}).json()["slots"]
    assert [s["start_at"][11:16] for s in slots[:2]] == ["06:15", "06:45"]
    off_grid = start + timedelta(minutes=2)
    data = {"court_id": cid, **interval(off_grid, 90)}
    invalid_end = off_grid + timedelta(minutes=90, seconds=1)
    post(client, "/bookings", player, {**data, "end_at": invalid_end.isoformat()}, 422)
    assert client.get("/api/bookings", headers=player).json() == []
    booked = post(client, "/bookings", player, data, 201)
    assert Decimal(booked["total_amount"]) == Decimal("300000.00")


def test_sport_lock_blocks_stale_checkout_without_writes(client, auth, court_payload, start):
    """Revised OD-08, TC-006-05 and TC-007-07."""
    admin, player = auth("admin@tests.example.com"), auth("player@tests.example.com")
    cid = post(client, "/courts", auth(), court_payload, 201)["id"]
    old = post(client, "/bookings", player, {"court_id": cid, **interval(start)}, 201)
    path = f"/api/courts/{cid}/availability"
    slots = client.get(path, params={"date": str(start.date())}).json()["slots"]
    free = next(s for s in slots if s["available"])
    stale = {"court_id": cid, "start_at": free["start_at"], "end_at": free["end_at"]}

    def counts():
        for db in client.app.dependency_overrides[get_db]():
            return [db.scalar(select(func.count()).select_from(model))
                    for model in (Booking, Payment, CourtAllocation, Notification)]

    before = counts()
    assert before == [1, 1, 1, 1]
    assert client.patch("/api/sports/1", headers=admin, json={"active": False}).status_code == 200
    for actor in (player, admin):
        assert "tạm ngừng" in post(client, "/bookings", actor, stale, 409)["detail"]
    assert counts() == before
    assert client.get("/api/bookings", headers=player).json() == [old]
    assert client.patch("/api/sports/1", headers=admin, json={"active": True}).status_code == 200
    post(client, "/bookings", player, stale, 201)
    assert counts() == [2, 2, 2, 2]


def test_pending_after_start_and_failed_move(client, auth, court_payload, start, monkeypatch):
    """OD-01/02, TC-009-04/05. Move the application clock beyond the original start."""
    owner, player = auth(), auth("player@tests.example.com")
    cid = post(client, "/courts", owner, court_payload, 201)["id"]

    def book(when, status):
        return post(client, "/bookings", player, {"court_id": cid, **interval(when)}, status)

    original = book(start, 201)
    taken = start + timedelta(hours=2)
    book(taken, 201)
    path = f"/bookings/{original['id']}"
    post(client, path + "/reschedule", player, interval(taken), 409)
    assert client.get("/api" + path, headers=player).json() == original
    book(start, 409)

    class AfterStart(datetime):
        @classmethod
        def now(cls, tz=None):
            return (start + timedelta(minutes=15)).astimezone(tz)

    monkeypatch.setattr(bookings, "datetime", AfterStart)
    monkeypatch.setattr(scheduling, "datetime", AfterStart)
    assert client.get("/api" + path, headers=player).json()["status"] == "PENDING"
    post(client, path + "/cancel", player, {}, 409)
    moved = post(client, path + "/reschedule", player, interval(start + timedelta(days=1), 90))
    assert moved["status"] == "PENDING" and moved["payment_status"] == "UNPAID"
    assert Decimal(moved["total_amount"]) == Decimal("300000.00")


def test_buffer_and_owner_edits(client, auth, court_payload, start):
    """OD-03, TC-005-04/05, TC-006-03, TC-007-02. Owner edits protect stored buffers."""
    owner, player = auth(), auth("player@tests.example.com")
    cid = post(client, "/courts", owner, {**court_payload, "buffer_minutes": 30}, 201)["id"]
    path = f"/courts/{cid}"
    end = start.replace(hour=22, minute=0)
    play = end - timedelta(hours=1)
    maintenance = interval(end, 30)
    post(client, path + "/maintenance", owner, maintenance, 201)
    availability = "/api" + path + f"/availability?date={play.date()}"
    assert client.get(availability).json()["slots"][-1]["available"]
    booking = post(client, "/bookings", player, {"court_id": cid, **interval(play)}, 201)
    assert Decimal(booking["total_amount"]) == Decimal("200000.00")
    assert not client.get(availability).json()["slots"][-1]["available"]
    post(client, path + "/maintenance", owner, interval(end, 15), 409)
    hours = [{"weekday": play.weekday(), "open_time": "06:00", "close_time": "22:15"}]
    assert client.put("/api" + path + "/hours", headers=owner, json=hours).status_code == 409
    assert len(client.get("/api" + path).json()["operating_hours"]) == 7
    post(client, "/bookings", player, {"court_id": cid, **interval(start)}, 201)
    for minutes, status in [(60, 409), (90, 201)]:
        data = {"court_id": cid, **interval(start + timedelta(minutes=minutes))}
        post(client, "/bookings", player, data, status)


def test_schedule_conflicts_and_court_identity(client, auth, court_payload, start):
    """OD-03/04/05, TC-014-01/03/04/05, TC-015-05. Exercise both allocation orders."""
    admin, player = auth("admin@tests.example.com"), auth("player@tests.example.com")
    courts = [post(client, "/courts", admin, {**court_payload, "name": name, "buffer_minutes": 30}, 201)
              for name in ("Court Alpha", "Court Bravo")]
    a, b = [c["id"] for c in courts]
    teams = [post(client, "/teams", player, {"name": f"Club {i}"}, 201)["id"] for i in range(4)]

    def league(name):
        t = post(client, "/tournaments", admin, {
            "name": name, "sport_id": 1, "starts_at": start.isoformat(),
            "ends_at": (start + timedelta(days=2)).isoformat(),
        }, 201)
        base = f"/tournaments/{t['id']}"
        for team in teams:
            reg = post(client, base + "/register", player, {"team_id": team}, 201)
            post(client, base + f"/registrations/{reg['id']}/approve", admin, {})
        matches = post(client, base + "/generate-fixtures", admin, {})
        assert len(matches) == 6
        return base, matches

    base, matches = league("First Cup")
    assert len({(m["home_team_id"], m["away_team_id"]) for m in matches}) == 6

    def schedule(index, cid, when, status=200):
        path = base + f"/matches/{matches[index]['id']}/schedule"
        return post(client, path, admin, {"court_id": cid, **interval(when)}, status)

    wrong = post(client, "/courts", admin, {**court_payload, "sport_id": 2}, 201)
    schedule(0, wrong["id"], start, 422)
    schedule(0, a, start - timedelta(minutes=30), 422)
    booking = {"court_id": a, **interval(start)}
    post(client, "/bookings", player, booking, 201)
    schedule(0, a, start, 409)
    schedule(0, a, start + timedelta(hours=1), 409)
    when = start + timedelta(minutes=90)
    match = schedule(0, a, when)
    assert match["court_name"] == courts[0]["name"]
    post(client, "/bookings", player, {"court_id": a, **interval(when)}, 409)
    schedule(1, a, when, 409)  # Disjoint teams on the same court.
    schedule(2, b, when, 409)  # Shared team on another court.
    schedule(0, a, start, 409)
    assert client.get("/api" + base + "/matches").json()[0] == match
    moved = schedule(0, b, when)
    assert moved["court_id"] == b and moved["court_name"] == courts[1]["name"]
    assert client.get("/api" + base + "/matches").json()[0] == moved
    first = base
    base, matches = league("Second Cup")
    schedule(0, b, when, 409)
    schedule(0, a, when)  # Same teams in a different tournament on a free court.
    closing_slot = start.replace(hour=21, minute=0)
    schedule(1, a, closing_slot)
    post(client, f"/courts/{a}/maintenance", admin, interval(closing_slot + timedelta(hours=1)), 409)
    cancelled = client.patch("/api" + first + "/status", headers=admin, json={"status": "CANCELLED"})
    assert cancelled.json()["status"] == "CANCELLED"
    post(client, "/bookings", player, {"court_id": b, **interval(when)}, 201)
