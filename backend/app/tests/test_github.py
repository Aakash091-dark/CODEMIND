from urllib.parse import parse_qs, urlparse

from cryptography.fernet import Fernet
from fastapi.testclient import TestClient

from app.core.config import get_settings
import app.api.v1.github as github_api


def _signup(client: TestClient) -> str:
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "display_name": "Alex Carter",
            "email": "alex@example.com",
            "password": "a-strong-password-123",
        },
    )
    assert response.status_code == 201
    return response.json()["access_token"]


def test_github_repositories_require_auth_and_report_disconnected(
    client: TestClient,
) -> None:
    unauthenticated = client.get("/api/v1/github/repositories")
    assert unauthenticated.status_code == 401

    token = _signup(client)
    response = client.get(
        "/api/v1/github/repositories",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "connected": False,
        "github_login": None,
        "repositories": [],
    }


def test_github_oauth_callback_connects_user_and_lists_repositories(
    client: TestClient,
    monkeypatch,
) -> None:
    monkeypatch.setenv("CODEMIND_GITHUB_CLIENT_ID", "test-client")
    monkeypatch.setenv("CODEMIND_GITHUB_CLIENT_SECRET", "test-secret")
    monkeypatch.setenv(
        "CODEMIND_GITHUB_TOKEN_ENCRYPTION_KEY",
        Fernet.generate_key().decode("ascii"),
    )
    get_settings.cache_clear()
    token = _signup(client)
    headers = {"Authorization": f"Bearer {token}"}

    connect = client.post("/api/v1/github/connect", headers=headers)
    assert connect.status_code == 200
    authorization_url = connect.json()["authorization_url"]
    query = parse_qs(urlparse(authorization_url).query)
    assert query["client_id"] == ["test-client"]
    assert query["scope"] == ["read:user user:email repo"]
    state = query["state"][0]

    monkeypatch.setattr(github_api, "exchange_code_for_token", lambda _: "github-token")
    monkeypatch.setattr(
        github_api,
        "get_github_profile",
        lambda _: {"id": 123, "login": "alex"},
    )
    monkeypatch.setattr(
        github_api,
        "encrypt_access_token",
        lambda access_token: f"encrypted:{access_token}",
    )
    callback = client.get(
        "/api/v1/github/callback",
        params={"code": "one-time-code", "state": state},
        follow_redirects=False,
    )
    assert callback.status_code == 303
    assert callback.headers["location"].endswith("/settings?github=connected")

    profile = client.get("/api/v1/auth/me", headers=headers).json()["user"]
    assert profile["github_connected"] is True
    assert profile["github_login"] == "alex"

    monkeypatch.setattr(github_api, "decrypt_access_token", lambda _: "github-token")
    monkeypatch.setattr(
        github_api,
        "list_authorized_repositories",
        lambda _: [
            {
                "id": 456,
                "name": "codemind",
                "full_name": "alex/codemind",
                "private": True,
                "html_url": "https://github.com/alex/codemind",
                "description": "A repository",
                "language": "Python",
                "default_branch": "main",
                "updated_at": "2025-01-02T03:04:05Z",
                "pushed_at": None,
            }
        ],
    )
    repositories = client.get("/api/v1/github/repositories", headers=headers)

    assert repositories.status_code == 200
    assert repositories.json()["connected"] is True
    assert repositories.json()["repositories"][0]["full_name"] == "alex/codemind"
    assert "github_access_token_encrypted" not in repositories.text

    replay = client.get(
        "/api/v1/github/callback",
        params={"code": "one-time-code", "state": state},
        follow_redirects=False,
    )
    assert replay.status_code == 303
    assert replay.headers["location"].endswith("/settings?github=invalid_state")


def test_github_connect_requires_oauth_configuration(
    client: TestClient,
    monkeypatch,
) -> None:
    monkeypatch.setenv("CODEMIND_GITHUB_CLIENT_ID", "")
    monkeypatch.setenv("CODEMIND_GITHUB_CLIENT_SECRET", "")
    monkeypatch.setenv("CODEMIND_GITHUB_TOKEN_ENCRYPTION_KEY", "")
    get_settings.cache_clear()
    token = _signup(client)
    response = client.post(
        "/api/v1/github/connect",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 503
    assert "GitHub OAuth is not configured" in response.json()["detail"]
