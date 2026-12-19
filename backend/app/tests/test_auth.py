import jwt
from fastapi.testclient import TestClient

from app.core.config import get_settings


def test_signup_returns_bearer_token_for_persisted_user(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "display_name": "Alex Carter",
            "email": "Alex@Example.com",
            "password": "a-strong-password-123",
        },
    )

    assert response.status_code == 201
    assert response.json()["user"]["email"] == "alex@example.com"
    assert "password_hash" not in response.json()["user"]
    assert "password" not in response.json()["user"]
    assert response.json()["token_type"] == "bearer"
    assert response.json()["expires_in"] > 0
    token = response.json()["access_token"]
    assert token.count(".") == 2
    claims = jwt.decode(
        token,
        get_settings().secret_key.get_secret_value(),
        algorithms=["HS256"],
        issuer="codemind-api",
    )
    assert claims["sub"] == response.json()["user"]["id"]
    assert claims["user_id"] == claims["sub"]
    assert claims["email"] == "alex@example.com"
    assert claims["display_name"] == "Alex Carter"

    current_user = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert current_user.status_code == 200
    assert current_user.json()["user"]["display_name"] == "Alex Carter"
    assert "set-cookie" not in response.headers


def test_signup_rejects_duplicate_email_case_insensitively(
    client: TestClient,
) -> None:
    payload = {
        "display_name": "Alex",
        "email": "alex@example.com",
        "password": "a-strong-password-123",
    }

    assert client.post("/api/v1/auth/signup", json=payload).status_code == 201
    payload["email"] = "Alex@Example.com"
    response = client.post("/api/v1/auth/signup", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "An account with this email already exists."


def test_signin_uses_normalized_email_and_rejects_invalid_password(
    client: TestClient,
) -> None:
    client.post(
        "/api/v1/auth/signup",
        json={
            "display_name": "Alex",
            "email": "alex@example.com",
            "password": "a-strong-password-123",
        },
    )

    success = client.post(
        "/api/v1/auth/signin",
        json={"email": "ALEX@example.com", "password": "a-strong-password-123"},
    )
    failure = client.post(
        "/api/v1/auth/signin",
        json={"email": "alex@example.com", "password": "wrong-password"},
    )

    assert success.status_code == 200
    assert success.json()["token_type"] == "bearer"
    assert failure.status_code == 401
    assert failure.json()["detail"] == "Email or password is incorrect."


def test_protected_profile_requires_valid_bearer_token(
    client: TestClient,
) -> None:
    unauthenticated = client.get("/api/v1/auth/me")
    assert unauthenticated.status_code == 401
    assert unauthenticated.headers["www-authenticate"] == "Bearer"

    invalid = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer not-a-jwt"},
    )
    assert invalid.status_code == 401


def test_signout_requires_bearer_and_returns_client_cleanup_guidance(
    client: TestClient,
) -> None:
    signup = client.post(
        "/api/v1/auth/signup",
        json={
            "display_name": "Alex",
            "email": "alex@example.com",
            "password": "a-strong-password-123",
        },
    )
    token = signup.json()["access_token"]

    response = client.post(
        "/api/v1/auth/signout",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert "Remove the bearer token" in response.json()["message"]


def test_signup_requires_a_valid_email_and_long_password(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "display_name": "Alex",
            "email": "not-an-email",
            "password": "short",
        },
    )

    assert response.status_code == 422


def test_signup_does_not_create_account_with_weak_session_signing_key(
    client: TestClient,
    monkeypatch,
) -> None:
    monkeypatch.setenv("CODEMIND_SECRET_KEY", "short-key")
    get_settings.cache_clear()

    response = client.post(
        "/api/v1/auth/signup",
        json={
            "display_name": "Alex",
            "email": "alex@example.com",
            "password": "a-strong-password-123",
        },
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "CODEMIND_SECRET_KEY must contain at least 32 characters."
