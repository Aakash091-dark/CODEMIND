from urllib.parse import parse_qs, urlparse

from fastapi.testclient import TestClient

import app.api.v1.github as github_api
import app.services.github.oauth as github_oauth
from app.core.database import get_session_factory
from app.models.user import User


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
    token = _signup(client)
    headers = {"Authorization": f"Bearer {token}"}

    configuration = client.post(
        "/api/v1/github/configuration",
        headers=headers,
        json={"client_id": "test-client", "client_secret": "test-secret"},
    )
    assert configuration.status_code == 200
    assert configuration.json()["configured"] is True
    assert "test-secret" not in configuration.text
    with get_session_factory()() as db:
        user = db.query(User).filter_by(email="alex@example.com").one()
        assert user.github_oauth_client_secret_encrypted != "test-secret"

    connect = client.post("/api/v1/github/connect", headers=headers)
    assert connect.status_code == 200
    authorization_url = connect.json()["authorization_url"]
    query = parse_qs(urlparse(authorization_url).query)
    assert query["client_id"] == ["test-client"]
    assert query["scope"] == ["read:user user:email repo"]
    state = query["state"][0]

    monkeypatch.setattr(
        github_api,
        "exchange_code_for_token",
        lambda code, client_id, client_secret: (
            "github-token"
            if (code, client_id, client_secret)
            == ("one-time-code", "test-client", "test-secret")
            else "wrong-token"
        ),
    )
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
    assert callback.headers["location"].endswith("/dashboard?github=connected")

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
                "owner": "alex",
                "branch_count": 4,
                "private": True,
                "html_url": "https://github.com/alex/codemind",
                "description": "A repository",
                "language": "Python",
                "default_branch": "main",
                "created_at": "2024-01-02T03:04:05Z",
                "updated_at": "2025-01-02T03:04:05Z",
                "pushed_at": None,
            }
        ],
    )
    repositories = client.get("/api/v1/github/repositories", headers=headers)

    assert repositories.status_code == 200
    assert repositories.json()["connected"] is True
    assert repositories.json()["repositories"][0]["full_name"] == "alex/codemind"
    assert repositories.json()["repositories"][0]["owner"] == "alex"
    assert repositories.json()["repositories"][0]["branch_count"] == 4
    assert repositories.json()["repositories"][0]["created_at"] == "2024-01-02T03:04:05Z"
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
) -> None:
    token = _signup(client)
    response = client.post(
        "/api/v1/github/connect",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 409
    assert "Set up your GitHub OAuth App in Settings" in response.json()["detail"]


def test_github_oauth_configuration_is_private_to_each_user(
    client: TestClient,
) -> None:
    first_token = _signup(client)
    second_token = client.post(
        "/api/v1/auth/signup",
        json={
            "display_name": "Sam",
            "email": "sam@example.com",
            "password": "a-strong-password-123",
        },
    ).json()["access_token"]
    saved = client.post(
        "/api/v1/github/configuration",
        headers={"Authorization": f"Bearer {first_token}"},
        json={"client_id": "first-client", "client_secret": "first-secret"},
    )
    second_config = client.get(
        "/api/v1/github/configuration",
        headers={"Authorization": f"Bearer {second_token}"},
    )

    assert saved.status_code == 200
    assert second_config.json()["configured"] is False
    assert "first-secret" not in second_config.text


def test_repository_listing_requests_all_visibility_and_paginates(
    monkeypatch,
) -> None:
    repository_requests: list[dict[str, str | int]] = []

    def request_json(method, url, *, access_token=None, data=None, params=None):
        assert method == "GET"
        assert access_token == "github-token"
        assert data is None
        assert params is not None
        if url == "https://api.github.com/user/repos":
            repository_requests.append(params)
            page = int(params["page"])
            repositories = [
                {
                    "id": (page - 1) * 100 + index,
                    "name": f"repo-{index}",
                    "full_name": f"owner/repo-{index}",
                    "owner": {"login": "owner"},
                    "private": index % 2 == 0,
                    "html_url": f"https://github.com/owner/repo-{index}",
                    "description": None,
                    "language": "Python",
                    "default_branch": "main",
                    "created_at": "2025-01-01T00:00:00Z",
                    "updated_at": "2026-12-21T00:00:00Z",
                    "pushed_at": None,
                }
                for index in range(100 if page == 1 else 1)
            ]
            return repositories, {}
        assert url.startswith("https://api.github.com/repos/owner/repo-")
        assert params == {"per_page": 1, "page": 1}
        return [{"name": "main"}], {}

    monkeypatch.setattr(github_oauth, "_request_json", request_json)

    repositories = github_oauth.list_authorized_repositories("github-token")

    assert len(repositories) == 101
    assert repositories[0]["private"] is True
    assert repositories[1]["private"] is False
    assert repositories[0]["owner"] == "owner"
    assert repositories[0]["created_at"] == "2025-01-01T00:00:00Z"
    assert repositories[0]["branch_count"] == 1
    assert [request["page"] for request in repository_requests] == [1, 2]
    assert all(
        request["visibility"] == "all" for request in repository_requests
    )
    assert all(
        request["affiliation"] == "owner,collaborator,organization_member"
        for request in repository_requests
    )


def test_repository_branch_count_reads_last_page_from_github_link_header(
    monkeypatch,
) -> None:
    def request_json(method, url, *, access_token=None, data=None, params=None):
        assert method == "GET"
        assert url == "https://api.github.com/repos/owner/project/branches"
        assert access_token == "github-token"
        assert params == {"per_page": 1, "page": 1}
        return (
            [{"name": "main"}],
            {
                "Link": (
                    '<https://api.github.com/repos/owner/project/branches?page=2>; rel="next", '
                    '<https://api.github.com/repos/owner/project/branches?page=12>; rel="last"'
                )
            },
        )

    monkeypatch.setattr(github_oauth, "_request_json", request_json)

    assert github_oauth._repository_branch_count("github-token", "owner", "project") == 12
