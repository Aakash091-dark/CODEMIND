from typing import Any
from urllib.parse import urlencode

import httpx
from cryptography.fernet import Fernet, InvalidToken

from app.core.config import Settings, get_settings

GITHUB_API_BASE = "https://api.github.com"
GITHUB_OAUTH_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_API_VERSION = "2022-11-28"
REPOSITORY_SCOPE = "repo"
PAGE_SIZE = 100


class GitHubIntegrationError(Exception):
    pass


class GitHubConfigurationError(GitHubIntegrationError):
    pass


def _fernet(settings: Settings) -> Fernet:
    key = settings.github_token_encryption_key
    if key is None or not key.get_secret_value():
        raise GitHubConfigurationError(
            "GitHub token encryption is not configured on the backend."
        )
    try:
        return Fernet(key.get_secret_value().encode("ascii"))
    except (ValueError, UnicodeEncodeError):
        raise GitHubConfigurationError(
            "The GitHub token encryption key is invalid."
        ) from None


def require_github_oauth_settings() -> tuple[str, str, Fernet]:
    settings = get_settings()
    if not settings.github_oauth_configured:
        raise GitHubConfigurationError(
            "GitHub OAuth is not configured. Set the GitHub client ID, "
            "client secret, and token encryption key."
        )

    client_id = settings.github_client_id
    client_secret = settings.github_client_secret
    if client_id is None or client_secret is None:
        raise GitHubConfigurationError(
            "GitHub OAuth is not configured on the backend."
        )
    return (
        client_id.get_secret_value(),
        client_secret.get_secret_value(),
        _fernet(settings),
    )


def build_authorization_url(state: str) -> str:
    client_id, _, _ = require_github_oauth_settings()
    settings = get_settings()
    parameters = {
        "client_id": client_id,
        "redirect_uri": settings.github_redirect_uri,
        "scope": "read:user user:email repo",
        "state": state,
    }
    return f"{GITHUB_OAUTH_URL}?{urlencode(parameters)}"


def encrypt_access_token(access_token: str) -> str:
    _, _, cipher = require_github_oauth_settings()
    return cipher.encrypt(access_token.encode("utf-8")).decode("ascii")


def decrypt_access_token(encrypted_access_token: str) -> str:
    _, _, cipher = require_github_oauth_settings()
    try:
        return cipher.decrypt(encrypted_access_token.encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeEncodeError, UnicodeDecodeError):
        raise GitHubIntegrationError(
            "The stored GitHub authorization cannot be decrypted. Reconnect GitHub."
        ) from None


def _request_json(
    method: str,
    url: str,
    *,
    access_token: str | None = None,
    data: dict[str, str] | None = None,
    params: dict[str, str | int] | None = None,
) -> tuple[Any, httpx.Headers]:
    headers = {
        "Accept": "application/json",
        "User-Agent": "CODEMIND",
    }
    if url.startswith(GITHUB_API_BASE):
        headers["X-GitHub-Api-Version"] = GITHUB_API_VERSION
    if access_token is not None:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        with httpx.Client(timeout=20.0) as client:
            response = client.request(
                method,
                url,
                headers=headers,
                data=data,
                params=params,
            )
            response.raise_for_status()
            return response.json(), response.headers
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 401:
            raise GitHubIntegrationError(
                "GitHub authorization has expired or was revoked. Reconnect GitHub."
            ) from None
        raise GitHubIntegrationError(
            f"GitHub returned an error while requesting data (HTTP {exc.response.status_code})."
        ) from None
    except httpx.RequestError:
        raise GitHubIntegrationError(
            "Could not reach GitHub. Check the backend network connection and try again."
        ) from None
    except ValueError:
        raise GitHubIntegrationError(
            "GitHub returned an invalid response."
        ) from None


def exchange_code_for_token(code: str) -> str:
    client_id, client_secret, _ = require_github_oauth_settings()
    payload, _ = _request_json(
        "POST",
        GITHUB_TOKEN_URL,
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "code": code,
            "redirect_uri": get_settings().github_redirect_uri,
        },
    )
    if not isinstance(payload, dict):
        raise GitHubIntegrationError("GitHub returned an invalid token response.")

    access_token = payload.get("access_token")
    if not isinstance(access_token, str) or not access_token:
        raise GitHubIntegrationError(
            "GitHub did not return an access token. Start the connection again."
        )

    scopes = {
        scope.strip()
        for scope in str(payload.get("scope", "")).replace(",", " ").split()
    }
    if REPOSITORY_SCOPE not in scopes:
        raise GitHubIntegrationError(
            "GitHub did not grant repository access. Authorize the requested "
            "repository permissions and try again."
        )
    return access_token


def get_github_profile(access_token: str) -> dict[str, Any]:
    payload, _ = _request_json(
        "GET",
        f"{GITHUB_API_BASE}/user",
        access_token=access_token,
    )
    if (
        not isinstance(payload, dict)
        or not isinstance(payload.get("id"), int)
        or not isinstance(payload.get("login"), str)
    ):
        raise GitHubIntegrationError("GitHub returned an invalid user profile.")
    return payload


def list_authorized_repositories(access_token: str) -> list[dict[str, Any]]:
    repositories: list[dict[str, Any]] = []
    page = 1
    while True:
        payload, _ = _request_json(
            "GET",
            f"{GITHUB_API_BASE}/user/repos",
            access_token=access_token,
            params={
                "affiliation": "owner,collaborator,organization_member",
                "per_page": PAGE_SIZE,
                "page": page,
                "sort": "updated",
                "visibility": "all",
            },
        )
        if not isinstance(payload, list):
            raise GitHubIntegrationError(
                "GitHub returned an invalid repository list."
            )

        for repository in payload:
            if (
                not isinstance(repository, dict)
                or not isinstance(repository.get("id"), int)
                or not isinstance(repository.get("name"), str)
                or not isinstance(repository.get("full_name"), str)
                or not isinstance(repository.get("private"), bool)
                or not isinstance(repository.get("html_url"), str)
                or not isinstance(repository.get("default_branch"), str)
                or not isinstance(repository.get("updated_at"), str)
            ):
                raise GitHubIntegrationError(
                    "GitHub returned repository data in an unexpected format."
                )
            repositories.append(
                {
                    "id": repository["id"],
                    "name": repository["name"],
                    "full_name": repository["full_name"],
                    "private": repository["private"],
                    "html_url": repository["html_url"],
                    "description": repository.get("description"),
                    "language": repository.get("language"),
                    "default_branch": repository["default_branch"],
                    "updated_at": repository["updated_at"],
                    "pushed_at": repository.get("pushed_at"),
                }
            )

        if len(payload) < PAGE_SIZE:
            return repositories
        page += 1
