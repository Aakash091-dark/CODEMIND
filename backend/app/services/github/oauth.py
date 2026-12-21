from base64 import urlsafe_b64encode
from concurrent.futures import ThreadPoolExecutor
from typing import Any
from urllib.parse import parse_qs, quote, urlencode, urlparse

import httpx
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from app.core.config import Settings, get_settings
from app.services.ingestion.repository_import import (
    MAX_ARCHIVE_BYTES,
    RepositoryArchive,
    RepositoryImportError,
    parse_repository_archive,
)

GITHUB_API_BASE = "https://api.github.com"
GITHUB_OAUTH_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_API_VERSION = "2022-11-28"
REPOSITORY_SCOPE = "repo"
PAGE_SIZE = 100
BRANCH_COUNT_WORKERS = 8


class GitHubIntegrationError(Exception):
    pass


class GitHubConfigurationError(GitHubIntegrationError):
    pass


def _fernet(settings: Settings) -> Fernet:
    key = settings.github_token_encryption_key
    if key is not None and key.get_secret_value():
        try:
            return Fernet(key.get_secret_value().encode("ascii"))
        except (ValueError, UnicodeEncodeError):
            raise GitHubConfigurationError(
                "The GitHub token encryption key is invalid."
            ) from None

    secret_key = settings.secret_key
    if secret_key is None or len(secret_key.get_secret_value()) < 32:
        raise GitHubConfigurationError(
            "CODEMIND_SECRET_KEY must contain at least 32 characters to encrypt GitHub credentials."
        )
    derived_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b"codemind-github-credential-encryption-v1",
        info=b"github-oauth-client-and-access-tokens",
    ).derive(secret_key.get_secret_value().encode("utf-8"))
    return Fernet(urlsafe_b64encode(derived_key))


def build_authorization_url(state: str, client_id: str) -> str:
    settings = get_settings()
    parameters = {
        "client_id": client_id,
        "redirect_uri": settings.github_redirect_uri,
        "scope": "read:user user:email repo",
        "state": state,
    }
    return f"{GITHUB_OAUTH_URL}?{urlencode(parameters)}"


def encrypt_credential(value: str) -> str:
    return _fernet(get_settings()).encrypt(value.encode("utf-8")).decode("ascii")


def decrypt_credential(encrypted_value: str) -> str:
    try:
        return _fernet(get_settings()).decrypt(encrypted_value.encode("ascii")).decode(
            "utf-8"
        )
    except (InvalidToken, UnicodeEncodeError, UnicodeDecodeError):
        raise GitHubIntegrationError(
            "Stored GitHub credentials cannot be decrypted. Update the GitHub app credentials."
        ) from None


def encrypt_access_token(access_token: str) -> str:
    return encrypt_credential(access_token)


def decrypt_access_token(encrypted_access_token: str) -> str:
    return decrypt_credential(encrypted_access_token)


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


def exchange_code_for_token(
    code: str,
    client_id: str,
    client_secret: str,
) -> str:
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


def _repository_branch_count(
    access_token: str,
    owner: str,
    repository: str,
) -> int:
    payload, headers = _request_json(
        "GET",
        f"{GITHUB_API_BASE}/repos/{owner}/{repository}/branches",
        access_token=access_token,
        params={"per_page": 1, "page": 1},
    )
    if not isinstance(payload, list):
        raise GitHubIntegrationError(
            "GitHub returned an invalid branch list."
        )
    if not payload:
        return 0

    link_header = headers.get("Link")
    if link_header:
        for link in link_header.split(","):
            url, separator, relation = link.strip().partition(";")
            if separator and 'rel="last"' in relation:
                page_values = parse_qs(urlparse(url.strip()[1:-1]).query).get("page")
                if page_values:
                    try:
                        return int(page_values[-1])
                    except ValueError:
                        raise GitHubIntegrationError(
                            "GitHub returned invalid branch pagination data."
                        ) from None
    return len(payload)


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
                or not isinstance(repository.get("created_at"), str)
                or not isinstance(repository.get("updated_at"), str)
                or not isinstance(repository.get("owner"), dict)
                or not isinstance(repository["owner"].get("login"), str)
            ):
                raise GitHubIntegrationError(
                    "GitHub returned repository data in an unexpected format."
                )
            repositories.append(
                {
                    "id": repository["id"],
                    "name": repository["name"],
                    "full_name": repository["full_name"],
                    "owner": repository["owner"]["login"],
                    "private": repository["private"],
                    "html_url": repository["html_url"],
                    "description": repository.get("description"),
                    "language": repository.get("language"),
                    "default_branch": repository["default_branch"],
                    "created_at": repository["created_at"],
                    "updated_at": repository["updated_at"],
                    "pushed_at": repository.get("pushed_at"),
                }
            )

        if len(payload) < PAGE_SIZE:
            break
        page += 1

    with ThreadPoolExecutor(max_workers=BRANCH_COUNT_WORKERS) as executor:
        branch_counts = executor.map(
            lambda repository: _repository_branch_count(
                access_token,
                repository["owner"],
                repository["name"],
            ),
            repositories,
        )
        for repository, branch_count in zip(repositories, branch_counts):
            repository["branch_count"] = branch_count

    return repositories


def fetch_authorized_repository_archive(
    access_token: str,
    repository_id: int,
) -> tuple[dict[str, str], RepositoryArchive]:
    page = 1
    metadata: dict[str, Any] | None = None
    while metadata is None:
        payload, _ = _request_json(
            "GET",
            f"{GITHUB_API_BASE}/user/repos",
            access_token=access_token,
            params={
                "affiliation": "owner,collaborator,organization_member",
                "per_page": PAGE_SIZE,
                "page": page,
                "visibility": "all",
            },
        )
        if not isinstance(payload, list):
            raise GitHubIntegrationError(
                "GitHub returned an invalid repository list."
            )
        metadata = next(
            (
                item
                for item in payload
                if isinstance(item, dict) and item.get("id") == repository_id
            ),
            None,
        )
        if metadata is not None or len(payload) < PAGE_SIZE:
            break
        page += 1

    if metadata is None:
        raise GitHubIntegrationError(
            "This repository is no longer available to the connected GitHub account."
        )
    full_name = metadata.get("full_name")
    default_branch = metadata.get("default_branch")
    if not isinstance(full_name, str) or not isinstance(default_branch, str):
        raise GitHubIntegrationError(
            "GitHub returned invalid repository metadata."
        )
    owner, separator, name = full_name.partition("/")
    if not separator or not owner or not name:
        raise GitHubIntegrationError(
            "GitHub returned invalid repository metadata."
        )

    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {access_token}",
        "User-Agent": "CODEMIND",
        "X-GitHub-Api-Version": GITHUB_API_VERSION,
    }
    archive_url = (
        f"{GITHUB_API_BASE}/repos/{quote(owner, safe='-._~')}/"
        f"{quote(name, safe='-._~')}/zipball/{quote(default_branch, safe='')}"
    )
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.get(archive_url, headers=headers)
            if response.status_code not in {301, 302, 303, 307, 308}:
                response.raise_for_status()
                raise GitHubIntegrationError(
                    "GitHub did not provide a downloadable repository archive."
                )
            location = response.headers.get("location")
            if not location:
                raise GitHubIntegrationError(
                    "GitHub returned an invalid archive location."
                )
            download_url = urlparse(location)
            if (
                download_url.scheme != "https"
                or download_url.hostname != "codeload.github.com"
                or download_url.port not in (None, 443)
            ):
                raise GitHubIntegrationError(
                    "GitHub returned an untrusted archive location."
                )
            with client.stream(
                "GET",
                location,
                headers={"User-Agent": "CODEMIND"},
            ) as download:
                download.raise_for_status()
                archive_bytes = bytearray()
                for chunk in download.iter_bytes():
                    archive_bytes.extend(chunk)
                    if len(archive_bytes) > MAX_ARCHIVE_BYTES:
                        raise GitHubIntegrationError(
                            "GitHub repository archives must be 25 MB or smaller."
                        )
    except GitHubIntegrationError:
        raise
    except httpx.HTTPStatusError as exc:
        raise GitHubIntegrationError(
            f"GitHub could not provide this repository (HTTP {exc.response.status_code})."
        ) from None
    except httpx.RequestError:
        raise GitHubIntegrationError(
            "Could not download the repository from GitHub. Check the backend network and try again."
        ) from None

    try:
        archive = parse_repository_archive(bytes(archive_bytes))
    except RepositoryImportError as exc:
        raise GitHubIntegrationError(str(exc)) from exc
    return (
        {
            "id": str(repository_id),
            "name": name,
            "full_name": full_name,
            "default_branch": default_branch,
        },
        archive,
    )
