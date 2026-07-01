from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserAdminUpdate, UserUpdate
from app.utils.helpers import AppException, apply_sorting, paginate_query
from fastapi import status


class UserService:
    def get_profile(self, db: Session, user_id: int) -> User:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise AppException(status.HTTP_404_NOT_FOUND, "User not found", "not_found")
        return user

    def update_profile(self, db: Session, user_id: int, data: UserUpdate) -> User:
        user = self.get_profile(db, user_id)
        update_data = data.model_dump(exclude_unset=True)
        if "email" in update_data:
            existing = db.query(User).filter(User.email == update_data["email"], User.id != user_id).first()
            if existing:
                raise AppException(status.HTTP_400_BAD_REQUEST, "Email already in use", "email_exists")
        for key, value in update_data.items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return user

    def list_users(self, db: Session, page=1, page_size=20, sort_by="created_at", sort_order="desc", search=None):
        query = db.query(User)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                (User.email.ilike(pattern)) | (User.username.ilike(pattern)) | (User.full_name.ilike(pattern))
            )
        query = apply_sorting(query, User, sort_by, sort_order)
        return paginate_query(query, page, page_size)

    def admin_update_user(self, db: Session, user_id: int, data: UserAdminUpdate) -> User:
        user = self.get_profile(db, user_id)
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return user
