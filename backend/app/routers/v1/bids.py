from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.bid import BidCreate, BidHistoryResponse, BidResponse
from app.schemas.common import APIResponse
from app.services.bid_service import BidService
from app.utils.deps import get_current_user
from app.websocket.manager import sync_broadcast_bid_update

router = APIRouter()
bid_service = BidService(broadcast_callback=sync_broadcast_bid_update)


@router.post("/auctions/{auction_id}", response_model=APIResponse[BidResponse])
def place_bid(
    auction_id: int,
    data: BidCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    bid = bid_service.place_bid(db, auction_id, current_user.id, data)
    return APIResponse(message="Bid placed successfully", data=bid)


@router.get("/auctions/{auction_id}/history", response_model=APIResponse[BidHistoryResponse])
def get_bid_history(
    auction_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    history = bid_service.get_bid_history(db, auction_id, page, page_size)
    meta = history.pop("meta", None)
    response_data = BidHistoryResponse(**history)
    return APIResponse(data=response_data, meta=meta)


@router.get("/auctions/{auction_id}/highest", response_model=APIResponse[BidResponse | None])
def get_highest_bid(auction_id: int, db: Session = Depends(get_db)):
    bid = bid_service.get_highest_bid(db, auction_id)
    return APIResponse(data=bid)


@router.get("/my-bids", response_model=APIResponse[list[BidResponse]])
def get_my_bids(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    items, meta = bid_service.get_user_bid_history(db, current_user.id, page, page_size)
    return APIResponse(data=items, meta=meta)
