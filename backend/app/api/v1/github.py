import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models.user import User
from app.schemas.auth import (
    GitHubConnectResponse,
    GitHubOAuthConfigurationRequest,
    GitHubOAuthConfigurationResponse,
    GitHubRepositoriesResponse,
    GitHubRepositoryResponse,
)
from app.services.github.oauth import (
    GitHubConfigurationError,
    GitHubIntegrationError,
    build_authorization_url,
    decrypt_access_token,
    decrypt_credential,
    encrypt_access_token,
    encrypt_credential,
    exchange_code_for_token,
    get_github_profile,
    list_authorized_repositories,
)

router = APIRouter(prefix="/github", tags=["GitHub"])
OAUTH_STATE_TTL = timedelta(minutes=10)


def _state_digest(state: str) -> str:
    return hashlib.sha256(state.encode("utf-8")).hexdigest()


def _settings_redirect(status_code: str) -> RedirectResponse:
    settings = get_settings()
    query = urlencode({"github": status_code})
    page = "dashboard" if status_code == "connected" else "settings"
    return RedirectResponse(
        f"{settings.frontend_url.rstrip('/')}/{page}?{query}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get(
    "/configuration",
    response_model=GitHubOAuthConfigurationResponse,
)
def get_github_configuration(
    user: User = Depends(get_current_user),
) -> GitHubOAuthConfigurationResponse:
    return GitHubOAuthConfigurationResponse(
        configured=bool(
            user.github_oauth_client_id
            and user.github_oauth_client_secret_encrypted
        ),
        redirect_uri=get_settings().github_redirect_uri,
        homepage_url=get_settings().frontend_url,
    )


@router.post(
    "/configuration",
    response_model=GitHubOAuthConfigurationResponse,
)
def save_github_configuration(
    payload: GitHubOAuthConfigurationRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GitHubOAuthConfigurationResponse:
    try:
        encrypted_secret = encrypt_credential(payload.client_secret)
    except GitHubConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    user.github_oauth_client_id = payload.client_id
    user.github_oauth_client_secret_encrypted = encrypted_secret
    user.github_connected = False
    user.github_login = None
    user.github_user_id = None
    user.github_access_token_encrypted = None
    user.github_connected_at = None
    user.github_oauth_state_hash = None
    user.github_oauth_state_expires_at = None
    db.commit()
    return GitHubOAuthConfigurationResponse(
        configured=True,
        redirect_uri=get_settings().github_redirect_uri,
        homepage_url=get_settings().frontend_url,
    )


@router.post("/connect", response_model=GitHubConnectResponse)
def begin_github_connection(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GitHubConnectResponse:
    if not user.github_oauth_client_id or not user.github_oauth_client_secret_encrypted:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Set up your GitHub OAuth App in Settings before connecting.",
        )

    state = secrets.token_urlsafe(32)
    try:
        authorization_url = build_authorization_url(
            state,
            user.github_oauth_client_id,
        )
    except GitHubConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    user.github_oauth_state_hash = _state_digest(state)
    user.github_oauth_state_expires_at = (
        datetime.now(UTC) + OAUTH_STATE_TTL
    )
    db.commit()
    return GitHubConnectResponse(authorization_url=authorization_url)


@router.get("/callback")
def github_oauth_callback(
    code: str | None = Query(default=None, max_length=2048),
    state: str | None = Query(default=None, max_length=256),
    error: str | None = Query(default=None, max_length=128),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    if error:
        return _settings_redirect("cancelled")
    if not code or not state:
        return _settings_redirect("invalid_callback")

    digest = _state_digest(state)
    user = db.scalar(
        select(User).where(User.github_oauth_state_hash == digest)
    )
    if user is None or user.github_oauth_state_expires_at is None:
        return _settings_redirect("invalid_state")

    expires_at = user.github_oauth_state_expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at <= datetime.now(UTC):
        user.github_oauth_state_hash = None
        user.github_oauth_state_expires_at = None
        db.commit()
        return _settings_redirect("expired_state")

    user_id: UUID = user.id
    client_id = user.github_oauth_client_id
    encrypted_client_secret = user.github_oauth_client_secret_encrypted
    consumed = db.execute(
        update(User)
        .where(
            User.id == user_id,
            User.github_oauth_state_hash == digest,
        )
        .values(
            github_oauth_state_hash=None,
            github_oauth_state_expires_at=None,
        )
    )
    if consumed.rowcount != 1:
        db.rollback()
        return _settings_redirect("invalid_state")
    db.commit()

    try:
        if not client_id or not encrypted_client_secret:
            return _settings_redirect("configuration_required")
        client_secret = decrypt_credential(encrypted_client_secret)
        access_token = exchange_code_for_token(code, client_id, client_secret)
        github_profile = get_github_profile(access_token)
        encrypted_access_token = encrypt_access_token(access_token)
    except GitHubIntegrationError:
        return _settings_redirect("connection_failed")

    user = db.get(User, user_id)
    if user is None:
        return _settings_redirect("account_unavailable")
    user.github_connected = True
    user.github_login = github_profile["login"]
    user.github_user_id = github_profile["id"]
    user.github_access_token_encrypted = encrypted_access_token
    user.github_connected_at = datetime.now(UTC)
    db.commit()
    return _settings_redirect("connected")


@router.get("/repositories", response_model=GitHubRepositoriesResponse)
def github_repositories(
    user: User = Depends(get_current_user),
) -> GitHubRepositoriesResponse:
    if not user.github_connected:
        return GitHubRepositoriesResponse(
            connected=False,
            github_login=None,
            repositories=[],
        )
    if not user.github_access_token_encrypted:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GitHub is marked connected but its authorization is unavailable. Reconnect GitHub.",
        )

    try:
        access_token = decrypt_access_token(user.github_access_token_encrypted)
        repositories = list_authorized_repositories(access_token)
    except GitHubConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except GitHubIntegrationError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    return GitHubRepositoriesResponse(
        connected=True,
        github_login=user.github_login,
        repositories=[
            GitHubRepositoryResponse.model_validate(repository)
            for repository in repositories
        ],
    )
