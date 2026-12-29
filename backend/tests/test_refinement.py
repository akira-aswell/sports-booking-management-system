"""Regression for the post-Sprint 3 refinements."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import select

from app.models import Payment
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
