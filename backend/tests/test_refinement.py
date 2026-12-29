"""Regression for the post-Sprint 3 refinements."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import select

from app.models import Booking, CourtAllocation, Notification, Payment
from app.services.payments import transfer_reference


@pytest.fixture
def order(client, auth, court_payload):
    cid = client.post("/api/courts", headers=auth(), json=court_payload).json()["id"]
    start = (datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")) + timedelta(days=9)).replace(
        hour=9, minute=0, second=0, microsecond=0
    )
    response = client.post("/api/bookings", headers=auth("player@tests.example.com"), json={
        "court_id": cid, "start_at": start.isoformat(), "end_at": (start + timedelta(hours=1)).isoformat(),
    })
    assert response.status_code == 201
    return response.json()


def test_transfer_reference_bounds():
    assert transfer_reference(125, "Cầu lông", "Hà Đông", " Nguyễn Văn A! ") == "CL-HD-NGUYENVANA-0125"
    assert transfer_reference(4, "Đá cầu", None, "Đặng 0-9") == "DC-NA-DANG09-0004"
    assert transfer_reference(12, "", "?", None) == "TT-NA-PLAYER-0012"
    code = transfer_reference(123456, "AA " * 50, "BB " * 50, "Nguyễn" * 30)
    assert len(code) == 100 and code.endswith("-123456") and code.isascii()


def test_reference_shared_immutable_and_private(client, db, auth, order):
    owner, admin = auth(), auth("admin@tests.example.com")
    player = auth("player@tests.example.com")
    path = f"/api/bookings/{order['id']}"
    code = order["payment_reference"]
    assert code == "BD-HBT-PLAYER-0001"
    assert client.patch("/api/sports/1", headers=admin, json={"name": "Đá bóng"}).status_code == 200
    for headers in (owner, player, admin):
        assert client.get(path, headers=headers).json() == order
    other = client.post("/api/auth/register", json={
        "email": "second@tests.example.com", "full_name": "Other", "role": "PLAYER", "password": "StrongPass123!",
    })
    assert other.status_code == 201
    stranger = {"Authorization": "Bearer " + other.json()["access_token"]}
    for headers, scope in [(stranger, "mine"), (auth("owner2@tests.example.com"), "owner")]:
        assert client.get(path, headers=headers).status_code == 403
        assert client.get("/api/bookings?scope=" + scope, headers=headers).json() == []
        for action in ("payment-submit", "payment-confirm"):
            assert client.post(path + "/" + action, headers=headers).status_code == 403
    assert client.post(path + "/payment-submit", headers=player).status_code == 409
    assert client.post(path + "/approve", headers=owner).status_code == 200
    for kwargs in ({}, {"json": {"reference": "CLIENT-CODE"}}):
        result = client.post(path + "/payment-submit", headers=player, **kwargs).json()
        assert result["payment_status"] == "SUBMITTED" and result["status"] == "CONFIRMED"
        assert result["payment_reference"] == code
    result = client.post(path + "/payment-confirm", headers=owner).json()
    assert result["payment_status"] == "PAID" and result["payment_reference"] == code
    assert db.scalar(select(Payment.reference)) == code


@pytest.mark.parametrize("legacy", ["OLD-TRANSFER", ""])
def test_legacy_payment(client, db, auth, order, legacy):
    payment = db.scalar(select(Payment))
    payment.reference = legacy
    db.commit()
    path = f"/api/bookings/{order['id']}"
    expected = legacy or "TT-NA-PLAYER-0001"
    assert client.get(path, headers=auth()).json()["payment_reference"] == expected
    db.refresh(payment)
    assert payment.reference == legacy
    assert client.post(path + "/approve", headers=auth()).status_code == 200
    submitted = client.post(path + "/payment-submit", headers=auth("player@tests.example.com"), json={})
    assert submitted.json()["payment_reference"] == expected
    db.refresh(payment)
    assert payment.reference == expected


def test_owner_tabs_and_sort_precede_limit(client, db, auth, order):
    owner, other = auth(), auth("owner2@tests.example.com")
    first = db.get(Booking, order["id"])
    for i in range(1, 206):
        start = first.start_at + timedelta(days=i)
        # Ties in creation time must not duplicate rows across pages.
        row = Booking(court_id=first.court_id, player_id=first.player_id, start_at=start,
                      end_at=start + timedelta(hours=1), created_at=first.created_at - timedelta(days=i // 2),
                      total_amount=100, status={1: "CONFIRMED", 2: "CANCELLED", 3: "REJECTED",
                                                4: "CONFIRMED"}.get(i, "PENDING"))
        row.payment = Payment(amount=100, status="SUBMITTED" if i in (1, 2) else "UNPAID")
        db.add(row)
    db.commit()
    counts = "/api/bookings/owner-counts"
    assert client.get(counts, headers=owner).json() == {
        "PENDING": 202, "CONFIRMED": 2, "SUBMITTED": 1, "CANCELLED": 1, "REJECTED": 1, "ALL": 206,
    }
    assert client.get(counts, headers=other).json()["ALL"] == 0
    assert client.get(counts, headers=auth("player@tests.example.com")).status_code == 403
    url = "/api/bookings?scope=owner&"

    def ids(params):
        result = client.get(url + params, headers=owner)
        assert result.status_code == 200
        return [b["id"] for b in result.json()]

    assert ids("tab=SUBMITTED") == [2]
    assert ids("tab=CONFIRMED") == [5, 2]
    assert ids("tab=REJECTED") == [4]
    assert ids("tab=CANCELLED") == [3]
    assert ids("tab=PENDING&sort=start_asc&limit=2") == [1, 6]
    assert ids("tab=PENDING&sort=start_asc&offset=200") == [205, 206]
    assert ids("sort=start_desc&limit=2") == [206, 205]
    assert ids("sort=created_desc&limit=2") == [2, 1]
    assert ids("sort=created_asc&limit=2") == [205, 206]
    assert ids("sort=created_asc&offset=2&limit=2") == [203, 204]
    for bad in ("sort=bad", "limit=201", "offset=-1", "tab=PAID"):
        assert client.get(url + bad, headers=owner).status_code == 422


@pytest.mark.parametrize("action", ["reject", "cancel"])
def test_distinct_decisions_and_notifications(client, db, auth, order, action):
    path = f"/api/bookings/{order['id']}/"
    owner, player = auth(), auth("player@tests.example.com")
    if action == "reject":
        result = client.post(path + action, headers=owner).json()
        assert (result["status"], result["payment_status"]) == ("REJECTED", "UNPAID")
        title, target = "Đơn đặt sân bị từ chối", order["player_id"]
    else:
        assert client.post(path + "approve", headers=owner).status_code == 200
        assert client.post(path + "payment-submit", headers=player).status_code == 200
        result = client.post(path + action, headers=player).json()
        assert (result["status"], result["payment_status"]) == ("CANCELLED", "REFUND_REVIEW")
        title, target = "Đơn đặt sân đã hủy", db.get(Booking, order["id"]).court.owner_id
    assert db.scalar(select(CourtAllocation.active)) is False
    event = db.scalar(select(Notification).order_by(Notification.id.desc()))
    assert event.user_id == target and event.title == title
    assert client.post(path + action, headers=owner).status_code == 409


def test_private_unread_total_beyond_list_cap(client, db, auth):
    owner = auth()
    other = auth("owner2@tests.example.com")
    uid = client.get("/api/auth/me", headers=owner).json()["id"]
    db.add_all(Notification(user_id=uid, title="Test", message=str(i)) for i in range(102))
    db.commit()
    path = "/api/notifications"
    count = path + "/unread-count"
    assert client.get(count).status_code == 401
    assert client.get(count, headers=owner).json() == {"count": 102}
    assert client.get(count, headers=other).json() == {"count": 0}
    rows = client.get(path, headers=owner).json()
    assert len(rows) == 100
    mark = f"{path}/{rows[0]['id']}/read"
    assert client.post(mark, headers=other).status_code == 404
    for _ in range(2):
        assert client.post(mark, headers=owner).json()["read"]
        assert client.get(count, headers=owner).json() == {"count": 101}


def test_admin_catalog_integrity(client, auth, court_payload):
    admin, owner = auth("admin@tests.example.com"), auth()
    path = "/api/sports"
    for name in ("   ", " a ", "x" * 101, None):
        assert client.post(path, headers=admin, json={"name": name}).status_code == 422
        assert client.patch(path + "/1", headers=admin, json={"name": name}).status_code == 422
    assert client.post(path, headers=owner, json={"name": "Squash"}).status_code == 403
    assert client.post(path, headers=admin, json={"name": " Tennis "}).status_code == 409
    assert client.patch(path + "/1", headers=admin, json={"name": " Tennis "}).status_code == 409
    created = client.post(path, headers=admin, json={"name": " Squash  "})
    assert created.status_code == 201 and created.json()["name"] == "Squash"
    unused = f"{path}/{created.json()['id']}"
    assert client.patch(unused, headers=admin, json={"name": " Đá cầu "}).json()["name"] == "Đá cầu"
    assert client.delete(unused).status_code == 401
    assert client.delete(unused, headers=owner).status_code == 403
    assert client.delete(unused, headers=admin).status_code == 204
    assert client.delete(unused, headers=admin).status_code == 404
    court = client.post("/api/courts", headers=admin, json=court_payload)
    assert court.status_code == 201
    start = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")) + timedelta(days=5)
    event = client.post("/api/tournaments", headers=admin, json={
        "name": "Tennis Cup", "sport_id": 2, "format": "ROUND_ROBIN", "max_teams": 4,
        "starts_at": start.isoformat(), "ends_at": (start + timedelta(days=3)).isoformat(),
        "location": "Hà Nội",
    })
    assert event.status_code == 201, event.text
    for sport_id in (1, 2):
        response = client.delete(f"{path}/{sport_id}", headers=admin)
        assert response.status_code == 409 and "khóa môn" in response.json()["detail"]
    assert client.get("/api/courts").json()["total"] == 1
    assert client.get(f"/api/tournaments/{event.json()['id']}").json()["sport_id"] == 2
