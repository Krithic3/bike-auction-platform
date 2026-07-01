from sqlalchemy.orm import Session, joinedload

from app.models.auction import Auction
from app.models.watchlist import Watchlist
from app.schemas.watchlist import WatchlistCreate
from app.utils.helpers import AppException, paginate_query
from fastapi import status


class WatchlistService:
    def list_watchlist(self, db: Session, user_id: int, page=1, page_size=20):
        query = (
            db.query(Watchlist)
            .options(joinedload(Watchlist.auction).joinedload(Auction.bike))
            .filter(Watchlist.user_id == user_id)
            .order_by(Watchlist.created_at.desc())
        )
        items, meta = paginate_query(query, page, page_size)
        return items, meta

    def add(self, db: Session, user_id: int, data: WatchlistCreate) -> Watchlist:
        auction = db.query(Auction).filter(Auction.id == data.auction_id).first()
        if not auction:
            raise AppException(status.HTTP_404_NOT_FOUND, "Auction not found", "not_found")
        existing = (
            db.query(Watchlist)
            .filter(Watchlist.user_id == user_id, Watchlist.auction_id == data.auction_id)
            .first()
        )
        if existing:
            return existing
        item = Watchlist(user_id=user_id, auction_id=data.auction_id)
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    def remove(self, db: Session, user_id: int, auction_id: int) -> None:
        item = (
            db.query(Watchlist)
            .filter(Watchlist.user_id == user_id, Watchlist.auction_id == auction_id)
            .first()
        )
        if not item:
            raise AppException(status.HTTP_404_NOT_FOUND, "Watchlist item not found", "not_found")
        db.delete(item)
        db.commit()
