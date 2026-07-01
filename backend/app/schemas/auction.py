from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.auction import AuctionStatus
from app.schemas.bike import BikeResponse
from app.schemas.user import UserResponse


class AuctionBase(BaseModel):
    bike_id: int
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None
    starting_price: float = Field(gt=0)
    reserve_price: float | None = Field(default=None, gt=0)
    min_bid_increment: float = Field(default=100.0, gt=0)
    start_time: datetime
    end_time: datetime


class AuctionCreate(AuctionBase):
    pass


class AuctionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = None
    starting_price: float | None = Field(default=None, gt=0)
    reserve_price: float | None = None
    min_bid_increment: float | None = Field(default=None, gt=0)
    start_time: datetime | None = None
    end_time: datetime | None = None
    status: AuctionStatus | None = None


class AuctionResponse(AuctionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    current_bid: float
    status: AuctionStatus
    winner_id: int | None
    bid_count: int
    created_by: int
    created_at: datetime
    updated_at: datetime
    bike: BikeResponse | None = None
    winner: UserResponse | None = None
    reserve_met: bool = False
    time_remaining_seconds: int | None = None


class AuctionListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    current_bid: float
    starting_price: float
    reserve_price: float | None
    status: AuctionStatus
    start_time: datetime
    end_time: datetime
    bid_count: int
    bike: BikeResponse | None = None
    reserve_met: bool = False


class AuctionAnalytics(BaseModel):
    total_auctions: int
    live_auctions: int
    completed_auctions: int
    scheduled_auctions: int
    total_bids: int
    total_revenue: float
    average_bid_amount: float
