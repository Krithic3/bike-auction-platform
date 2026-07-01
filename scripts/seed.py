"""Seed database with sample data."""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import Base, SessionLocal, engine
from app.models.auction import Auction, AuctionStatus
from app.models.bid import Bid
from app.models.bike import Bike
from app.models.user import User, UserRole
from app.models.watchlist import Watchlist
from app.utils.security import hash_password

SAMPLE_IMAGES = [
    "https://images.unsplash.com/photo-1558981403-c5f9899a28bc?w=800",
    "https://images.unsplash.com/photo-1568772585407-9361f9bf3a87?w=800",
    "https://images.unsplash.com/photo-1609630875171-b1321377ee65?w=800",
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        if db.query(User).count() > 0:
            print("Database already seeded. Skipping.")
            return

        admin = User(
            email="admin@bikeauction.com",
            username="admin",
            full_name="Platform Admin",
            hashed_password=hash_password("Admin123!"),
            role=UserRole.ADMIN,
        )
        buyer1 = User(
            email="john@example.com",
            username="john_rider",
            full_name="John Rider",
            hashed_password=hash_password("Buyer123!"),
            role=UserRole.BUYER,
        )
        buyer2 = User(
            email="sarah@example.com",
            username="sarah_moto",
            full_name="Sarah Moto",
            hashed_password=hash_password("Buyer123!"),
            role=UserRole.BUYER,
        )
        db.add_all([admin, buyer1, buyer2])
        db.flush()

        bikes_data = [
            {
                "make": "Harley-Davidson",
                "model": "Street Glide",
                "year": 2021,
                "mileage": 8500,
                "engine_cc": 1868,
                "color": "Black",
                "condition": "Excellent",
                "description": "Well-maintained touring bike with premium audio system.",
                "location": "Austin, TX",
            },
            {
                "make": "Ducati",
                "model": "Panigale V4",
                "year": 2022,
                "mileage": 3200,
                "engine_cc": 1103,
                "color": "Red",
                "condition": "Like New",
                "description": "Track-ready superbike with carbon fiber accents.",
                "location": "Miami, FL",
            },
            {
                "make": "BMW",
                "model": "R1250GS",
                "year": 2020,
                "mileage": 15000,
                "engine_cc": 1254,
                "color": "Grey",
                "condition": "Good",
                "description": "Adventure touring bike, perfect for long rides.",
                "location": "Denver, CO",
            },
            {
                "make": "Yamaha",
                "model": "MT-09",
                "year": 2023,
                "mileage": 1200,
                "engine_cc": 890,
                "color": "Blue",
                "condition": "Excellent",
                "description": "Naked sport bike with aggressive styling.",
                "location": "Seattle, WA",
            },
            {
                "make": "Kawasaki",
                "model": "Ninja ZX-10R",
                "year": 2021,
                "mileage": 5600,
                "engine_cc": 998,
                "color": "Green",
                "condition": "Very Good",
                "description": "World Superbike championship inspired.",
                "location": "Chicago, IL",
            },
        ]

        bikes = []
        for i, data in enumerate(bikes_data):
            bike = Bike(**data, images=json.dumps([SAMPLE_IMAGES[i % len(SAMPLE_IMAGES)]]))
            bikes.append(bike)
        db.add_all(bikes)
        db.flush()

        now = datetime.now(timezone.utc)

        auctions_data = [
            {
                "bike": bikes[0],
                "title": "2021 Harley-Davidson Street Glide",
                "starting_price": 15000,
                "reserve_price": 18000,
                "status": AuctionStatus.LIVE,
                "start_time": now - timedelta(hours=1),
                "end_time": now + timedelta(hours=23),
                "current_bid": 16200,
            },
            {
                "bike": bikes[1],
                "title": "2022 Ducati Panigale V4",
                "starting_price": 20000,
                "reserve_price": 24000,
                "status": AuctionStatus.LIVE,
                "start_time": now - timedelta(hours=2),
                "end_time": now + timedelta(hours=10),
                "current_bid": 21500,
            },
            {
                "bike": bikes[2],
                "title": "2020 BMW R1250GS Adventure",
                "starting_price": 12000,
                "reserve_price": 15000,
                "status": AuctionStatus.SCHEDULED,
                "start_time": now + timedelta(days=1),
                "end_time": now + timedelta(days=2),
                "current_bid": 0,
            },
            {
                "bike": bikes[3],
                "title": "2023 Yamaha MT-09 SP",
                "starting_price": 8000,
                "reserve_price": 9500,
                "status": AuctionStatus.SCHEDULED,
                "start_time": now + timedelta(days=2),
                "end_time": now + timedelta(days=3),
                "current_bid": 0,
            },
            {
                "bike": bikes[4],
                "title": "2021 Kawasaki Ninja ZX-10R",
                "starting_price": 11000,
                "reserve_price": 13000,
                "status": AuctionStatus.COMPLETED,
                "start_time": now - timedelta(days=5),
                "end_time": now - timedelta(days=4),
                "current_bid": 12500,
            },
        ]

        auctions = []
        for data in auctions_data:
            bike = data.pop("bike")
            current_bid = data.pop("current_bid")
            auction = Auction(
                bike_id=bike.id,
                current_bid=current_bid,
                bid_count=0,
                created_by=admin.id,
                min_bid_increment=100,
                **data,
            )
            auctions.append(auction)
        db.add_all(auctions)
        db.flush()

        bids = [
            Bid(auction_id=auctions[0].id, user_id=buyer1.id, amount=15500, is_winning=False),
            Bid(auction_id=auctions[0].id, user_id=buyer2.id, amount=16200, is_winning=True),
            Bid(auction_id=auctions[1].id, user_id=buyer1.id, amount=20500, is_winning=False),
            Bid(auction_id=auctions[1].id, user_id=buyer2.id, amount=21500, is_winning=True),
            Bid(auction_id=auctions[4].id, user_id=buyer1.id, amount=12000, is_winning=False),
            Bid(auction_id=auctions[4].id, user_id=buyer2.id, amount=12500, is_winning=True),
        ]
        auctions[0].bid_count = 2
        auctions[1].bid_count = 2
        auctions[4].bid_count = 2
        auctions[4].winner_id = buyer2.id
        db.add_all(bids)

        watchlist = [
            Watchlist(user_id=buyer1.id, auction_id=auctions[0].id),
            Watchlist(user_id=buyer1.id, auction_id=auctions[1].id),
            Watchlist(user_id=buyer2.id, auction_id=auctions[2].id),
        ]
        db.add_all(watchlist)

        db.commit()
        print("Database seeded successfully!")
        print("Admin: admin@bikeauction.com / Admin123!")
        print("Buyer: john@example.com / Buyer123!")
    except Exception as exc:
        db.rollback()
        raise exc
    finally:
        db.close()


if __name__ == "__main__":
    seed()
