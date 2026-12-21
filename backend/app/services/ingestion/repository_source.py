from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.imported_repository import ImportedRepository, ImportedRepositoryFile
from app.models.user import User
from app.services.github.oauth import (
    GitHubIntegrationError,
    decrypt_access_token,
    fetch_authorized_repository_archive,
)
from app.services.ingestion.repository_import import RepositoryFileContent


class RepositorySourceError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


@dataclass(frozen=True)
class RepositorySource:
    id: str
    name: str
    full_name: str
    source_type: str
    default_branch: str | None
    files: list[RepositoryFileContent]


def load_repository_source(
    repository_id: str,
    source_type: str,
    user: User,
    db: Session,
) -> RepositorySource:
    if source_type == "github":
        if not repository_id.isdecimal():
            raise RepositorySourceError("Invalid GitHub repository ID.")
        if not user.github_connected or not user.github_access_token_encrypted:
            raise RepositorySourceError(
                "Connect GitHub before analyzing this repository.", 409
            )
        try:
            access_token = decrypt_access_token(
                user.github_access_token_encrypted
            )
            repository, archive = fetch_authorized_repository_archive(
                access_token,
                int(repository_id),
            )
        except GitHubIntegrationError as exc:
            raise RepositorySourceError(str(exc), 502) from exc
        return RepositorySource(
            id=repository["id"],
            name=repository["name"],
            full_name=repository["full_name"],
            source_type="github",
            default_branch=repository["default_branch"],
            files=archive.files,
        )

    if source_type not in {"public_url", "zip"}:
        raise RepositorySourceError("Unsupported repository source type.")
    try:
        parsed_id = UUID(repository_id)
    except ValueError:
        raise RepositorySourceError("Invalid imported repository ID.") from None

    repository = db.scalar(
        select(ImportedRepository).where(
            ImportedRepository.id == parsed_id,
            ImportedRepository.owner_user_id == user.id,
        )
    )
    if repository is None:
        raise RepositorySourceError("Repository not found.", 404)
    if repository.source_type != source_type:
        raise RepositorySourceError("Repository source type does not match.", 404)

    files = db.scalars(
        select(ImportedRepositoryFile)
        .where(ImportedRepositoryFile.repository_id == repository.id)
        .order_by(ImportedRepositoryFile.path)
    ).all()
    if not files:
        raise RepositorySourceError(
            "This repository has no indexed text files. Import its source files before analyzing it.",
            422,
        )
    return RepositorySource(
        id=str(repository.id),
        name=repository.name,
        full_name=repository.full_name,
        source_type=repository.source_type,
        default_branch=repository.default_branch,
        files=[
            RepositoryFileContent(
                path=file.path,
                content=file.content,
                size_bytes=file.size_bytes,
            )
            for file in files
        ],
    )
