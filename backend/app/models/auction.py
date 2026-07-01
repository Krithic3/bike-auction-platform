import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AuctionStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    LIVE = "live"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Auction(Base):
    __tablename__ = "auctions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    bike_id: Mapped[int] = mapped_column(ForeignKey("bikes.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    starting_price: Mapped[float] = mapped_column(Float, nullable=False)
    reserve_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    current_bid: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    min_bid_increment: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)
    status: Mapped[AuctionStatus] = mapped_column(
        Enum(AuctionStatus, native_enum=False), default=AuctionStatus.DRAFT, nullable=False, index=True
    )
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    winner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    bid_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    bike: Mapped["Bike"] = relationship("Bike", back_populates="auctions")
    bids: Mapped[list["Bid"]] = relationship("Bid", back_populates="auction")
    winner: Mapped["User | None"] = relationship("User", foreign_keys=[winner_id])
    watchlist_items: Mapped[list["Watchlist"]] = relationship("Watchlist", back_populates="auction")
