from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.schemas.auth import (
    AuthResponse,
    MessageResponse,
    SignInRequest,
    SignUpRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["authentication"])


def _ensure_auth_configured() -> None:
    settings = get_settings()
    if settings.secret_key is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "CODEMIND_SECRET_KEY is not configured. "
                "Set it before using account APIs."
            ),
        )
    if len(settings.secret_key.get_secret_value()) < 32:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="CODEMIND_SECRET_KEY must contain at least 32 characters.",
        )


def _create_token_response(user: User) -> TokenResponse:
    _ensure_auth_configured()
    settings = get_settings()
    try:
        token = create_access_token(user.id, user.email, user.display_name)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    return TokenResponse(
        user=UserResponse.model_validate(user),
        access_token=token,
        expires_in=settings.auth_token_expiry_minutes * 60,
    )


@router.post(
    "/signup",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def sign_up(
    payload: SignUpRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    _ensure_auth_configured()
    email = str(payload.email).strip().lower()
    if db.scalar(select(User.id).where(User.email == email)) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=email,
        display_name=payload.display_name,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from None

    return _create_token_response(user)


@router.post("/signin", response_model=TokenResponse)
def sign_in(
    payload: SignInRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    _ensure_auth_configured()
    email = str(payload.email).strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    if not verify_password(
        payload.password,
        user.password_hash if user is not None else None,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect.",
        )

    return _create_token_response(user)


@router.get("/me", response_model=AuthResponse)
def current_user(
    user: User = Depends(get_current_user),
) -> AuthResponse:
    return AuthResponse(user=UserResponse.model_validate(user))


@router.post("/signout", response_model=MessageResponse)
def sign_out(_: User = Depends(get_current_user)) -> MessageResponse:
    return MessageResponse(
        message="Remove the bearer token from the client. It remains valid until expiry."
    )
