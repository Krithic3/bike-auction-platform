from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.auction import AuctionStatus
from app.schemas.auction import AuctionAnalytics, AuctionCreate, AuctionListResponse, AuctionResponse, AuctionUpdate
from app.schemas.common import APIResponse
from app.services.auction_service import AuctionService
from app.utils.deps import get_current_admin, get_optional_user

router = APIRouter()
auction_service = AuctionService()


@router.get("/stats", response_model=APIResponse[dict])
def get_public_stats(db: Session = Depends(get_db)):
    stats = auction_service.get_stats(db)
    return APIResponse(data=stats)


@router.get("/analytics", response_model=APIResponse[AuctionAnalytics])
def get_analytics(db: Session = Depends(get_db), _: object = Depends(get_current_admin)):
    analytics = auction_service.get_analytics(db)
    return APIResponse(data=analytics)


@router.get("", response_model=APIResponse[list[AuctionListResponse]])
def list_auctions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = "created_at",
    sort_order: str = "desc",
    search: str | None = None,
    status: AuctionStatus | None = None,
    db: Session = Depends(get_db),
):
    items, meta = auction_service.list_auctions(db, page, page_size, sort_by, sort_order, search, status)
    return APIResponse(data=items, meta=meta)


@router.get("/{auction_id}", response_model=APIResponse[AuctionResponse])
def get_auction(auction_id: int, db: Session = Depends(get_db)):
    auction = auction_service.get_auction(db, auction_id)
    return APIResponse(data=auction)


@router.post("", response_model=APIResponse[AuctionResponse])
def create_auction(
    data: AuctionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    auction = auction_service.create_auction(db, data, current_user.id)
    return APIResponse(message="Auction created", data=auction)


@router.put("/{auction_id}", response_model=APIResponse[AuctionResponse])
def update_auction(
    auction_id: int,
    data: AuctionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    auction = auction_service.update_auction(db, auction_id, data, current_user.id)
    return APIResponse(message="Auction updated", data=auction)


@router.delete("/{auction_id}", response_model=APIResponse[None])
def delete_auction(
    auction_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    auction_service.delete_auction(db, auction_id, current_user.id)
    return APIResponse(message="Auction deleted")


@router.post("/{auction_id}/start", response_model=APIResponse[AuctionResponse])
def start_auction(
    auction_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    auction = auction_service.start_auction(db, auction_id, current_user.id)
    return APIResponse(message="Auction started", data=auction)


@router.post("/{auction_id}/end", response_model=APIResponse[AuctionResponse])
def end_auction(
    auction_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    auction = auction_service.end_auction(db, auction_id, current_user.id)
    return APIResponse(message="Auction ended", data=auction)
