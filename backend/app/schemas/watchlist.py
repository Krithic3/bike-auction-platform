from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.auction import AuctionListResponse


class WatchlistCreate(BaseModel):
    auction_id: int


class WatchlistResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    auction_id: int
    created_at: datetime
    auction: AuctionListResponse | None = None
