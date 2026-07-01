from datetime import datetime, timedelta, timezone

from tests.conftest import get_auth_header
from tests.test_auctions import create_auction, create_bike


def test_place_bid(client, admin_user, buyer_user):
    admin_headers = get_auth_header(client, "admin@test.com", "Admin123!")
    buyer_headers = get_auth_header(client, "buyer@test.com", "Buyer123!")

    bike = create_bike(client, admin_headers)
    auction = create_auction(client, admin_headers, bike["id"], status="live")

    response = client.post(
        f"/api/v1/bids/auctions/{auction['id']}",
        headers=buyer_headers,
        json={"amount": 5100},
    )
    assert response.status_code == 200
    assert response.json()["data"]["amount"] == 5100


def test_reject_low_bid(client, admin_user, buyer_user):
    admin_headers = get_auth_header(client, "admin@test.com", "Admin123!")
    buyer_headers = get_auth_header(client, "buyer@test.com", "Buyer123!")

    bike = create_bike(client, admin_headers)
    auction = create_auction(client, admin_headers, bike["id"], status="live")

    client.post(
        f"/api/v1/bids/auctions/{auction['id']}",
        headers=buyer_headers,
        json={"amount": 5100},
    )

    response = client.post(
        f"/api/v1/bids/auctions/{auction['id']}",
        headers=buyer_headers,
        json={"amount": 5150},
    )
    assert response.status_code == 400


def test_bid_history(client, admin_user, buyer_user):
    admin_headers = get_auth_header(client, "admin@test.com", "Admin123!")
    buyer_headers = get_auth_header(client, "buyer@test.com", "Buyer123!")

    bike = create_bike(client, admin_headers)
    auction = create_auction(client, admin_headers, bike["id"], status="live")

    client.post(
        f"/api/v1/bids/auctions/{auction['id']}",
        headers=buyer_headers,
        json={"amount": 5100},
    )

    response = client.get(f"/api/v1/bids/auctions/{auction['id']}/history")
    assert response.status_code == 200
    assert response.json()["data"]["total_bids"] == 1


def test_my_bids(client, admin_user, buyer_user):
    admin_headers = get_auth_header(client, "admin@test.com", "Admin123!")
    buyer_headers = get_auth_header(client, "buyer@test.com", "Buyer123!")

    bike = create_bike(client, admin_headers)
    auction = create_auction(client, admin_headers, bike["id"], status="live")

    client.post(
        f"/api/v1/bids/auctions/{auction['id']}",
        headers=buyer_headers,
        json={"amount": 5100},
    )

    response = client.get("/api/v1/bids/my-bids", headers=buyer_headers)
    assert response.status_code == 200
    assert len(response.json()["data"]) >= 1
