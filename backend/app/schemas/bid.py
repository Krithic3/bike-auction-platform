from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserResponse


class BidCreate(BaseModel):
    amount: float = Field(gt=0)


class BidResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    auction_id: int
    user_id: int
    amount: float
    is_winning: bool
    created_at: datetime
    user: UserResponse | None = None


class BidHistoryResponse(BaseModel):
    auction_id: int
    highest_bid: float
    total_bids: int
    bids: list[BidResponse]
