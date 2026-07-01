from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.watchlist import WatchlistCreate, WatchlistResponse
from app.services.watchlist_service import WatchlistService
from app.utils.deps import get_current_user

router = APIRouter()
watchlist_service = WatchlistService()


@router.get("", response_model=APIResponse[list[WatchlistResponse]])
def list_watchlist(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    items, meta = watchlist_service.list_watchlist(db, current_user.id, page, page_size)
    return APIResponse(data=items, meta=meta)


@router.post("", response_model=APIResponse[WatchlistResponse])
def add_to_watchlist(
    data: WatchlistCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    item = watchlist_service.add(db, current_user.id, data)
    return APIResponse(message="Added to watchlist", data=item)


@router.delete("/{auction_id}", response_model=APIResponse[None])
def remove_from_watchlist(
    auction_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    watchlist_service.remove(db, current_user.id, auction_id)
    return APIResponse(message="Removed from watchlist")
