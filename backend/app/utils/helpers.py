import json
import math
from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException, status


class AppException(HTTPException):
    def __init__(self, status_code: int, message: str, code: str = "error", details: dict | None = None):
        super().__init__(status_code=status_code, detail=message)
        self.code = code
        self.details = details


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def serialize_images(images: list[str] | str) -> str:
    if isinstance(images, str):
        return images
    return json.dumps(images)


def parse_images(images: str | list[str]) -> list[str]:
    if isinstance(images, list):
        return images
    try:
        return json.loads(images)
    except (json.JSONDecodeError, TypeError):
        return [images] if images else []


def paginate_query(query, page: int, page_size: int):
    page = max(1, page)
    page_size = min(max(1, page_size), 100)
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, {
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": math.ceil(total / page_size) if total else 0,
    }


def apply_sorting(query, model, sort_by: str, sort_order: str):
    column = getattr(model, sort_by, None)
    if column is None:
        column = model.created_at
    if sort_order.lower() == "asc":
        return query.order_by(column.asc())
    return query.order_by(column.desc())


def auction_reserve_met(auction) -> bool:
    if auction.reserve_price is None:
        return True
    current = auction.current_bid if auction.current_bid > 0 else auction.starting_price
    return current >= auction.reserve_price


def auction_time_remaining(auction) -> int | None:
    status = auction.status.value if hasattr(auction.status, "value") else auction.status
    if status != "live":
        return None
    now = utc_now()
    end = auction.end_time
    if end.tzinfo is None:
        end = end.replace(tzinfo=timezone.utc)
    remaining = (end - now).total_seconds()
    return max(0, int(remaining))


def ensure_admin(user):
    if user.role.value != "admin":
        raise AppException(status.HTTP_403_FORBIDDEN, "Admin access required", "forbidden")


def ensure_active_user(user):
    if not user.is_active:
        raise AppException(status.HTTP_403_FORBIDDEN, "Account is deactivated", "inactive_user")
