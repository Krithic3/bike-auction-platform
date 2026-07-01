from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.bike import BikeCreate, BikeResponse, BikeUpdate
from app.schemas.common import APIResponse
from app.services.bike_service import BikeService
from app.utils.deps import get_current_admin, get_current_user, get_optional_user

router = APIRouter()
bike_service = BikeService()


@router.get("", response_model=APIResponse[list[BikeResponse]])
def list_bikes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = "created_at",
    sort_order: str = "desc",
    search: str | None = None,
    db: Session = Depends(get_db),
):
    items, meta = bike_service.list_bikes(db, page, page_size, sort_by, sort_order, search)
    return APIResponse(data=items, meta=meta)


@router.get("/{bike_id}", response_model=APIResponse[BikeResponse])
def get_bike(bike_id: int, db: Session = Depends(get_db)):
    bike = bike_service.get_bike(db, bike_id)
    return APIResponse(data=bike)


@router.post("", response_model=APIResponse[BikeResponse])
def create_bike(
    data: BikeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    bike = bike_service.create_bike(db, data, current_user.id)
    return APIResponse(message="Bike created", data=bike)


@router.put("/{bike_id}", response_model=APIResponse[BikeResponse])
def update_bike(
    bike_id: int,
    data: BikeUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    bike = bike_service.update_bike(db, bike_id, data, current_user.id)
    return APIResponse(message="Bike updated", data=bike)


@router.delete("/{bike_id}", response_model=APIResponse[None])
def delete_bike(
    bike_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    bike_service.delete_bike(db, bike_id, current_user.id)
    return APIResponse(message="Bike deleted")
