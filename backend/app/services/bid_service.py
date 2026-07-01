from sqlalchemy.orm import Session, joinedload

from app.models.auction import Auction, AuctionStatus
from app.models.bid import Bid
from app.schemas.bid import BidCreate
from app.services.audit_service import create_audit_log
from app.utils.helpers import AppException, auction_reserve_met, utc_now
from fastapi import status


class BidService:
    def __init__(self, broadcast_callback=None):
        self.broadcast_callback = broadcast_callback

    def place_bid(self, db: Session, auction_id: int, user_id: int, data: BidCreate) -> Bid:
        auction = db.query(Auction).filter(Auction.id == auction_id).with_for_update().first()
        if not auction:
            raise AppException(status.HTTP_404_NOT_FOUND, "Auction not found", "not_found")
        if auction.status != AuctionStatus.LIVE:
            raise AppException(status.HTTP_400_BAD_REQUEST, "Auction is not live", "not_live")

        now = utc_now()
        end_time = auction.end_time
        if end_time.tzinfo is None:
            from datetime import timezone
            end_time = end_time.replace(tzinfo=timezone.utc)
        if now >= end_time:
            raise AppException(status.HTTP_400_BAD_REQUEST, "Auction has ended", "auction_ended")

        min_bid = auction.current_bid if auction.current_bid > 0 else auction.starting_price
        required = min_bid + auction.min_bid_increment
        if data.amount < required:
            raise AppException(
                status.HTTP_400_BAD_REQUEST,
                f"Bid must be at least ${required:.2f}",
                "bid_too_low",
                {"minimum_bid": required},
            )

        db.query(Bid).filter(Bid.auction_id == auction_id, Bid.is_winning.is_(True)).update(
            {"is_winning": False}
        )

        bid = Bid(auction_id=auction_id, user_id=user_id, amount=data.amount, is_winning=True)
        auction.current_bid = data.amount
        auction.bid_count += 1
        db.add(bid)
        db.commit()
        db.refresh(bid)

        create_audit_log(db, "bid_placed", "bid", bid.id, user_id, details=f"amount={data.amount}")

        bid = (
            db.query(Bid)
            .options(joinedload(Bid.user))
            .filter(Bid.id == bid.id)
            .first()
        )

        if self.broadcast_callback:
            self.broadcast_callback(
                auction_id,
                {
                    "type": "new_bid",
                    "bid": {
                        "id": bid.id,
                        "amount": bid.amount,
                        "user_id": bid.user_id,
                        "username": bid.user.username if bid.user else None,
                        "created_at": bid.created_at.isoformat(),
                    },
                    "auction": {
                        "id": auction.id,
                        "current_bid": auction.current_bid,
                        "bid_count": auction.bid_count,
                        "reserve_met": auction_reserve_met(auction),
                    },
                },
            )

        return bid

    def get_bid_history(self, db: Session, auction_id: int, page: int = 1, page_size: int = 50):
        auction = db.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            raise AppException(status.HTTP_404_NOT_FOUND, "Auction not found", "not_found")

        query = (
            db.query(Bid)
            .options(joinedload(Bid.user))
            .filter(Bid.auction_id == auction_id)
            .order_by(Bid.created_at.desc())
        )
        from app.utils.helpers import paginate_query
        items, meta = paginate_query(query, page, page_size)
        highest = auction.current_bid
        return {
            "auction_id": auction_id,
            "highest_bid": highest,
            "total_bids": auction.bid_count,
            "bids": items,
            "meta": meta,
        }

    def get_user_bid_history(self, db: Session, user_id: int, page: int = 1, page_size: int = 20):
        query = (
            db.query(Bid)
            .options(joinedload(Bid.auction).joinedload(Auction.bike), joinedload(Bid.user))
            .filter(Bid.user_id == user_id)
            .order_by(Bid.created_at.desc())
        )
        from app.utils.helpers import paginate_query
        items, meta = paginate_query(query, page, page_size)
        return items, meta

    def get_highest_bid(self, db: Session, auction_id: int) -> Bid | None:
        return (
            db.query(Bid)
            .options(joinedload(Bid.user))
            .filter(Bid.auction_id == auction_id, Bid.is_winning.is_(True))
            .first()
        )
