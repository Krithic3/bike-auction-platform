import json
from datetime import datetime, timedelta, timezone

from tests.conftest import get_auth_header


def create_bike(client, headers):
    response = client.post(
        "/api/v1/bikes",
        headers=headers,
        json={
            "make": "Honda",
            "model": "CBR600",
            "year": 2020,
            "mileage": 5000,
            "engine_cc": 599,
            "color": "Red",
            "condition": "Good",
            "images": ["https://example.com/bike.jpg"],
        },
    )
    return response.json()["data"]


def create_auction(client, headers, bike_id, status="scheduled"):
    now = datetime.now(timezone.utc)
    response = client.post(
        "/api/v1/auctions",
        headers=headers,
        json={
            "bike_id": bike_id,
            "title": "Test Auction",
            "starting_price": 5000,
            "reserve_price": 6000,
            "min_bid_increment": 100,
            "start_time": (now - timedelta(hours=1)).isoformat(),
            "end_time": (now + timedelta(hours=24)).isoformat(),
        },
    )
    auction = response.json()["data"]
    if status == "live":
        client.post(f"/api/v1/auctions/{auction['id']}/start", headers=headers)
        auction = client.get(f"/api/v1/auctions/{auction['id']}").json()["data"]
    return auction


def test_create_bike(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "Admin123!")
    bike = create_bike(client, headers)
    assert bike["make"] == "Honda"


def test_list_bikes(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "Admin123!")
    create_bike(client, headers)
    response = client.get("/api/v1/bikes")
    assert response.status_code == 200
    assert len(response.json()["data"]) >= 1


def test_create_auction(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "Admin123!")
    bike = create_bike(client, headers)
    auction = create_auction(client, headers, bike["id"])
    assert auction["title"] == "Test Auction"
    assert auction["status"] == "scheduled"


def test_start_auction(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "Admin123!")
    bike = create_bike(client, headers)
    auction = create_auction(client, headers, bike["id"])
    response = client.post(f"/api/v1/auctions/{auction['id']}/start", headers=headers)
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "live"


def test_list_auctions_filter(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "Admin123!")
    bike = create_bike(client, headers)
    create_auction(client, headers, bike["id"])
    response = client.get("/api/v1/auctions?status=scheduled")
    assert response.status_code == 200


def test_auction_analytics(client, admin_user):
    headers = get_auth_header(client, "admin@test.com", "Admin123!")
    response = client.get("/api/v1/auctions/analytics", headers=headers)
    assert response.status_code == 200
    assert "total_auctions" in response.json()["data"]
