from fastapi import APIRouter, Depends, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import ForgotPasswordRequest, LoginRequest, RefreshTokenRequest, TokenResponse
from app.schemas.common import APIResponse
from app.schemas.user import UserCreate, UserResponse
from app.services.auth_service import AuthService
from app.utils.deps import get_current_user

router = APIRouter()
auth_service = AuthService()
limiter = Limiter(key_func=get_remote_address)


@router.post("/register", response_model=APIResponse[UserResponse])
@limiter.limit("10/minute")
def register(request: Request, data: UserCreate, db: Session = Depends(get_db)):
    user = auth_service.register(db, data)
    return APIResponse(message="Registration successful", data=user)


@router.post("/login", response_model=APIResponse[TokenResponse])
@limiter.limit("20/minute")
def login(request: Request, data: LoginRequest, db: Session = Depends(get_db)):
    tokens = auth_service.login(db, data)
    return APIResponse(message="Login successful", data=tokens)


@router.post("/refresh", response_model=APIResponse[TokenResponse])
def refresh_token(data: RefreshTokenRequest, db: Session = Depends(get_db)):
    tokens = auth_service.refresh(db, data)
    return APIResponse(message="Token refreshed", data=tokens)


@router.post("/forgot-password", response_model=APIResponse[dict])
@limiter.limit("5/minute")
def forgot_password(request: Request, data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    result = auth_service.forgot_password(db, data.email)
    return APIResponse(message=result["message"], data=result)


@router.get("/me", response_model=APIResponse[UserResponse])
def get_me(current_user=Depends(get_current_user)):
    return APIResponse(data=current_user)
