from io import BytesIO
from uuid import UUID
from zipfile import ZIP_DEFLATED, ZipFile

from fastapi.testclient import TestClient

import app.api.v1.repositories as repositories_api
from app.models.imported_repository import ImportedRepository, ImportedRepositoryFile
from app.services.ingestion.repository_import import (
    PublicRepositoryImport,
    RepositoryArchive,
    RepositoryFileContent,
)


def _signup(client: TestClient, email: str = "alex@example.com") -> str:
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "display_name": "Alex Carter",
            "email": email,
            "password": "a-strong-password-123",
        },
    )
    assert response.status_code == 201
    return response.json()["access_token"]


def _make_zip(entries: dict[str, bytes]) -> bytes:
    archive = BytesIO()
    with ZipFile(archive, "w", ZIP_DEFLATED) as zipped:
        for path, content in entries.items():
            zipped.writestr(path, content)
    return archive.getvalue()


def test_upload_zip_persists_text_files_and_only_lists_for_owner(
    client: TestClient,
) -> None:
    token = _signup(client)
    archive_bytes = _make_zip(
        {
            "demo-main/README.md": b"# Demo",
            "demo-main/src/main.py": b"print('hello')\n",
            "demo-main/image.bin": b"\x00\x01\x02",
        }
    )

    response = client.post(
        "/api/v1/repositories/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("demo.zip", archive_bytes, "application/zip")},
    )

    assert response.status_code == 201
    imported = response.json()
    assert imported["repository"]["source_type"] == "zip"
    assert imported["repository"]["name"] == "demo"
    assert imported["repository"]["file_count"] == 2
    assert imported["files_imported"] == 2
    assert imported["files_skipped"] == 1

    repository_id = imported["repository"]["id"]
    listed = client.get(
        "/api/v1/repositories",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert listed.status_code == 200
    assert listed.json()["repositories"][0]["id"] == repository_id

    other_token = _signup(client, "other@example.com")
    other_list = client.get(
        "/api/v1/repositories",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert other_list.status_code == 200
    assert other_list.json()["repositories"] == []

    from app.core.database import get_session_factory

    with get_session_factory()() as db:
        repository = db.get(ImportedRepository, UUID(repository_id))
        assert repository is not None
        files = db.query(ImportedRepositoryFile).filter_by(
            repository_id=repository.id
        ).all()
        assert {file.path: file.content for file in files} == {
            "README.md": "# Demo",
            "src/main.py": "print('hello')\n",
        }


def test_upload_rejects_path_traversal_and_invalid_zip(client: TestClient) -> None:
    token = _signup(client)
    headers = {"Authorization": f"Bearer {token}"}

    traversal = client.post(
        "/api/v1/repositories/upload",
        headers=headers,
        files={
            "file": (
                "unsafe.zip",
                _make_zip({"demo/../../outside.txt": b"not allowed"}),
                "application/zip",
            )
        },
    )
    invalid_zip = client.post(
        "/api/v1/repositories/upload",
        headers=headers,
        files={"file": ("not-a-zip.zip", b"plain text", "application/zip")},
    )

    assert traversal.status_code == 422
    assert "unsafe file path" in traversal.json()["detail"]
    assert invalid_zip.status_code == 422
    assert "valid ZIP" in invalid_zip.json()["detail"]


def test_public_repository_url_import_persists_files_and_rejects_duplicates(
    client: TestClient,
    monkeypatch,
) -> None:
    token = _signup(client)
    archive = RepositoryArchive(
        files=[
            RepositoryFileContent(
                path="README.md",
                content="# Public repository",
                size_bytes=19,
            )
        ],
        skipped_files=0,
    )
    monkeypatch.setattr(
        repositories_api,
        "import_public_github_repository",
        lambda _: PublicRepositoryImport(
            name="demo",
            full_name="acme/demo",
            source_url="https://github.com/acme/demo",
            description="Example",
            default_branch="main",
            archive=archive,
        ),
    )
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"repository_url": "https://github.com/acme/demo.git"}

    response = client.post(
        "/api/v1/repositories/import-url",
        headers=headers,
        json=payload,
    )
    duplicate = client.post(
        "/api/v1/repositories/import-url",
        headers=headers,
        json=payload,
    )

    assert response.status_code == 201
    assert response.json()["repository"]["source_url"] == "https://github.com/acme/demo"
    assert response.json()["files_imported"] == 1
    assert duplicate.status_code == 409


def test_public_repository_url_rejects_non_github_urls(client: TestClient) -> None:
    token = _signup(client)

    response = client.post(
        "/api/v1/repositories/import-url",
        headers={"Authorization": f"Bearer {token}"},
        json={"repository_url": "http://127.0.0.1/private"},
    )

    assert response.status_code == 422
    assert "public GitHub repository URL" in response.json()["detail"]


def test_repository_import_endpoints_require_bearer_auth(client: TestClient) -> None:
    response = client.get("/api/v1/repositories")

    assert response.status_code == 401
