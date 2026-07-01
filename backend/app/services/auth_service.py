from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.schemas.auth import LoginRequest, RefreshTokenRequest
from app.schemas.user import UserCreate
from app.services.audit_service import create_audit_log
from app.utils.helpers import AppException
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from fastapi import status


class AuthService:
    def register(self, db: Session, data: UserCreate) -> User:
        if db.query(User).filter(User.email == data.email).first():
            raise AppException(status.HTTP_400_BAD_REQUEST, "Email already registered", "email_exists")
        if db.query(User).filter(User.username == data.username).first():
            raise AppException(status.HTTP_400_BAD_REQUEST, "Username already taken", "username_exists")

        user = User(
            email=data.email,
            username=data.username,
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
            role=UserRole.BUYER,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        create_audit_log(db, "user_registered", "user", user.id, user.id)
        return user

    def login(self, db: Session, data: LoginRequest) -> dict:
        user = db.query(User).filter(User.email == data.email).first()
        if not user or not verify_password(data.password, user.hashed_password):
            raise AppException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials", "invalid_credentials")
        if not user.is_active:
            raise AppException(status.HTTP_403_FORBIDDEN, "Account is deactivated", "inactive_user")

        create_audit_log(db, "user_login", "user", user.id, user.id)
        return {
            "access_token": create_access_token(str(user.id), user.role.value),
            "refresh_token": create_refresh_token(str(user.id)),
            "token_type": "bearer",
        }

    def refresh(self, db: Session, data: RefreshTokenRequest) -> dict:
        try:
            payload = decode_token(data.refresh_token)
            if payload.get("type") != "refresh":
                raise AppException(status.HTTP_401_UNAUTHORIZED, "Invalid refresh token", "invalid_token")
            user_id = int(payload.get("sub"))
        except (ValueError, TypeError):
            raise AppException(status.HTTP_401_UNAUTHORIZED, "Invalid refresh token", "invalid_token") from None

        user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()
        if not user:
            raise AppException(status.HTTP_401_UNAUTHORIZED, "User not found", "user_not_found")

        return {
            "access_token": create_access_token(str(user.id), user.role.value),
            "refresh_token": create_refresh_token(str(user.id)),
            "token_type": "bearer",
        }

    def forgot_password(self, db: Session, email: str) -> dict:
        user = db.query(User).filter(User.email == email).first()
        if user:
            create_audit_log(db, "password_reset_requested", "user", user.id, user.id)
        return {"message": "If the email exists, reset instructions have been sent"}
