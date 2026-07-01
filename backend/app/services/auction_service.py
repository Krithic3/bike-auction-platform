import json
from datetime import datetime, timezone

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.models.auction import Auction, AuctionStatus
from app.models.bid import Bid
from app.models.bike import Bike
from app.schemas.auction import AuctionAnalytics, AuctionCreate, AuctionUpdate
from app.services.audit_service import create_audit_log
from app.utils.helpers import (
    AppException,
    apply_sorting,
    auction_reserve_met,
    auction_time_remaining,
    paginate_query,
    serialize_images,
    utc_now,
)
from fastapi import status


class AuctionService:
    def _enrich_auction(self, auction: Auction) -> Auction:
        auction.reserve_met = auction_reserve_met(auction)
        auction.time_remaining_seconds = auction_time_remaining(auction)
        return auction

    def list_auctions(
        self,
        db: Session,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        search: str | None = None,
        status_filter: AuctionStatus | None = None,
    ):
        query = db.query(Auction).options(joinedload(Auction.bike), joinedload(Auction.winner))
        if status_filter:
            query = query.filter(Auction.status == status_filter)
        if search:
            pattern = f"%{search}%"
            query = query.filter(or_(Auction.title.ilike(pattern), Auction.description.ilike(pattern)))
        query = apply_sorting(query, Auction, sort_by, sort_order)
        items, meta = paginate_query(query, page, page_size)
        return [self._enrich_auction(a) for a in items], meta

    def get_auction(self, db: Session, auction_id: int) -> Auction:
        auction = (
            db.query(Auction)
            .options(joinedload(Auction.bike), joinedload(Auction.winner))
            .filter(Auction.id == auction_id)
            .first()
        )
        if not auction:
            raise AppException(status.HTTP_404_NOT_FOUND, "Auction not found", "not_found")
        return self._enrich_auction(auction)

    def create_auction(self, db: Session, data: AuctionCreate, user_id: int) -> Auction:
        bike = db.query(Bike).filter(Bike.id == data.bike_id).first()
        if not bike:
            raise AppException(status.HTTP_404_NOT_FOUND, "Bike not found", "bike_not_found")
        if data.end_time <= data.start_time:
            raise AppException(status.HTTP_400_BAD_REQUEST, "End time must be after start time", "invalid_dates")

        auction = Auction(
            **data.model_dump(),
            current_bid=0,
            status=AuctionStatus.SCHEDULED,
            created_by=user_id,
        )
        db.add(auction)
        db.commit()
        db.refresh(auction)
        create_audit_log(db, "auction_created", "auction", auction.id, user_id)
        return self.get_auction(db, auction.id)

    def update_auction(self, db: Session, auction_id: int, data: AuctionUpdate, user_id: int) -> Auction:
        auction = self.get_auction(db, auction_id)
        if auction.status == AuctionStatus.LIVE:
            raise AppException(status.HTTP_400_BAD_REQUEST, "Cannot edit live auction", "auction_live")
        if auction.status == AuctionStatus.COMPLETED:
            raise AppException(status.HTTP_400_BAD_REQUEST, "Cannot edit completed auction", "auction_completed")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(auction, key, value)
        db.commit()
        create_audit_log(db, "auction_updated", "auction", auction.id, user_id)
        return self.get_auction(db, auction.id)

    def delete_auction(self, db: Session, auction_id: int, user_id: int) -> None:
        auction = self.get_auction(db, auction_id)
        if auction.status == AuctionStatus.LIVE:
            raise AppException(status.HTTP_400_BAD_REQUEST, "Cannot delete live auction", "auction_live")
        db.delete(auction)
        db.commit()
        create_audit_log(db, "auction_deleted", "auction", auction_id, user_id)

    def start_auction(self, db: Session, auction_id: int, user_id: int) -> Auction:
        auction = self.get_auction(db, auction_id)
        if auction.status not in (AuctionStatus.DRAFT, AuctionStatus.SCHEDULED):
            raise AppException(status.HTTP_400_BAD_REQUEST, "Auction cannot be started", "invalid_status")
        auction.status = AuctionStatus.LIVE
        db.commit()
        create_audit_log(db, "auction_started", "auction", auction.id, user_id)
        return self.get_auction(db, auction.id)

    def end_auction(self, db: Session, auction_id: int, user_id: int | None = None) -> Auction:
        auction = self.get_auction(db, auction_id)
        if auction.status != AuctionStatus.LIVE:
            raise AppException(status.HTTP_400_BAD_REQUEST, "Auction is not live", "not_live")

        winning_bid = (
            db.query(Bid)
            .filter(Bid.auction_id == auction_id, Bid.is_winning.is_(True))
            .first()
        )
        if winning_bid and auction_reserve_met(auction):
            auction.winner_id = winning_bid.user_id
        else:
            auction.winner_id = None

        auction.status = AuctionStatus.COMPLETED
        db.commit()
        if user_id:
            create_audit_log(db, "auction_ended", "auction", auction.id, user_id)
        return self.get_auction(db, auction.id)

    def get_analytics(self, db: Session) -> AuctionAnalytics:
        total = db.query(func.count(Auction.id)).scalar() or 0
        live = db.query(func.count(Auction.id)).filter(Auction.status == AuctionStatus.LIVE).scalar() or 0
        completed = db.query(func.count(Auction.id)).filter(Auction.status == AuctionStatus.COMPLETED).scalar() or 0
        scheduled = db.query(func.count(Auction.id)).filter(Auction.status == AuctionStatus.SCHEDULED).scalar() or 0
        total_bids = db.query(func.count(Bid.id)).scalar() or 0
        total_revenue = db.query(func.coalesce(func.sum(Bid.amount), 0)).filter(Bid.is_winning.is_(True)).scalar() or 0
        avg_bid = db.query(func.coalesce(func.avg(Bid.amount), 0)).scalar() or 0

        return AuctionAnalytics(
            total_auctions=total,
            live_auctions=live,
            completed_auctions=completed,
            scheduled_auctions=scheduled,
            total_bids=total_bids,
            total_revenue=float(total_revenue),
            average_bid_amount=float(avg_bid),
        )

    def process_expired_auctions(self, db: Session) -> list[int]:
        now = utc_now()
        expired = (
            db.query(Auction)
            .filter(Auction.status == AuctionStatus.LIVE, Auction.end_time <= now)
            .all()
        )
        closed_ids = []
        for auction in expired:
            self.end_auction(db, auction.id)
            closed_ids.append(auction.id)
        return closed_ids

    def activate_scheduled_auctions(self, db: Session) -> list[int]:
        now = utc_now()
        scheduled = (
            db.query(Auction)
            .filter(
                Auction.status == AuctionStatus.SCHEDULED,
                Auction.start_time <= now,
                Auction.end_time > now,
            )
            .all()
        )
        activated = []
        for auction in scheduled:
            auction.status = AuctionStatus.LIVE
            activated.append(auction.id)
        if activated:
            db.commit()
        return activated

    def get_stats(self, db: Session) -> dict:
        live_count = db.query(func.count(Auction.id)).filter(Auction.status == AuctionStatus.LIVE).scalar() or 0
        total_bids = db.query(func.count(Bid.id)).scalar() or 0
        total_users = db.query(func.count()).select_from(Bike).scalar() or 0
        completed = db.query(func.count(Auction.id)).filter(Auction.status == AuctionStatus.COMPLETED).scalar() or 0
        return {
            "live_auctions": live_count,
            "total_bids": total_bids,
            "total_bikes": total_users,
            "completed_auctions": completed,
        }
