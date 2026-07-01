from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import UserRole
from app.schemas.common import APIResponse, PaginatedMeta
from app.schemas.user import UserAdminUpdate, UserResponse, UserUpdate
from app.services.user_service import UserService
from app.utils.deps import get_current_admin, get_current_user

router = APIRouter()
user_service = UserService()


@router.get("/me", response_model=APIResponse[UserResponse])
def get_profile(current_user=Depends(get_current_user)):
    return APIResponse(data=current_user)


@router.put("/me", response_model=APIResponse[UserResponse])
def update_profile(data: UserUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    user = user_service.update_profile(db, current_user.id, data)
    return APIResponse(message="Profile updated", data=user)


@router.get("", response_model=APIResponse[list[UserResponse]])
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = "created_at",
    sort_order: str = "desc",
    search: str | None = None,
    db: Session = Depends(get_db),
    _: object = Depends(get_current_admin),
):
    items, meta = user_service.list_users(db, page, page_size, sort_by, sort_order, search)
    return APIResponse(data=items, meta=meta)


@router.put("/{user_id}", response_model=APIResponse[UserResponse])
def admin_update_user(
    user_id: int,
    data: UserAdminUpdate,
    db: Session = Depends(get_db),
    _: object = Depends(get_current_admin),
):
    user = user_service.admin_update_user(db, user_id, data)
    return APIResponse(message="User updated", data=user)
