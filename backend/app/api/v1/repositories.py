from pathlib import PurePosixPath

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.imported_repository import ImportedRepository, ImportedRepositoryFile
from app.models.user import User
from app.schemas.auth import (
    ImportedRepositoryListResponse,
    ImportedRepositoryResponse,
    PublicRepositoryImportRequest,
    RepositoryImportResponse,
)
from app.services.ingestion.repository_import import (
    MAX_ARCHIVE_BYTES,
    RepositoryArchive,
    RepositoryImportError,
    import_public_github_repository,
    normalize_public_github_url,
    parse_repository_archive,
)

router = APIRouter(prefix="/repositories", tags=["repositories"])


def _persist_repository(
    *,
    archive: RepositoryArchive,
    name: str,
    full_name: str,
    source_type: str,
    source_url: str | None,
    description: str | None,
    default_branch: str | None,
    user: User,
    db: Session,
) -> RepositoryImportResponse:
    if source_url is not None:
        existing = db.scalar(
            select(ImportedRepository.id).where(
                ImportedRepository.owner_user_id == user.id,
                ImportedRepository.source_url == source_url,
            )
        )
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You have already imported this GitHub repository.",
            )

    repository = ImportedRepository(
        owner_user_id=user.id,
        name=name,
        full_name=full_name,
        source_type=source_type,
        source_url=source_url,
        description=description,
        default_branch=default_branch,
        file_count=len(archive.files),
        total_size_bytes=sum(file.size_bytes for file in archive.files),
    )
    db.add(repository)
    try:
        db.flush()
        db.add_all(
            [
                ImportedRepositoryFile(
                    repository_id=repository.id,
                    path=file.path,
                    content=file.content,
                    size_bytes=file.size_bytes,
                )
                for file in archive.files
            ]
        )
        db.commit()
        db.refresh(repository)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This repository has already been imported.",
        ) from None

    return RepositoryImportResponse(
        repository=ImportedRepositoryResponse.model_validate(repository),
        files_imported=len(archive.files),
        files_skipped=archive.skipped_files,
    )


@router.get("", response_model=ImportedRepositoryListResponse)
def list_imported_repositories(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ImportedRepositoryListResponse:
    repositories = db.scalars(
        select(ImportedRepository)
        .where(ImportedRepository.owner_user_id == user.id)
        .order_by(ImportedRepository.created_at.desc())
    ).all()
    return ImportedRepositoryListResponse(
        repositories=[
            ImportedRepositoryResponse.model_validate(repository)
            for repository in repositories
        ]
    )


@router.post(
    "/import-url",
    response_model=RepositoryImportResponse,
    status_code=status.HTTP_201_CREATED,
)
def import_public_repository(
    payload: PublicRepositoryImportRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RepositoryImportResponse:
    try:
        _, _, normalized_url = normalize_public_github_url(payload.repository_url)
    except RepositoryImportError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
        ) from exc
    existing = db.scalar(
        select(ImportedRepository.id).where(
            ImportedRepository.owner_user_id == user.id,
            ImportedRepository.source_url == normalized_url,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already imported this GitHub repository.",
        )

    try:
        imported = import_public_github_repository(normalized_url)
    except RepositoryImportError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
        ) from exc
    return _persist_repository(
        archive=imported.archive,
        name=imported.name,
        full_name=imported.full_name,
        source_type="public_url",
        source_url=imported.source_url,
        description=imported.description,
        default_branch=imported.default_branch,
        user=user,
        db=db,
    )


@router.post(
    "/upload",
    response_model=RepositoryImportResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_repository_zip(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RepositoryImportResponse:
    try:
        archive_bytes = await file.read(MAX_ARCHIVE_BYTES + 1)
    finally:
        await file.close()
    if len(archive_bytes) > MAX_ARCHIVE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="ZIP files must be 25 MB or smaller.",
        )
    try:
        archive = parse_repository_archive(archive_bytes)
    except RepositoryImportError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
        ) from exc

    filename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1]
    name = PurePosixPath(filename).stem[:255] or "uploaded-repository"
    return _persist_repository(
        archive=archive,
        name=name,
        full_name=name,
        source_type="zip",
        source_url=None,
        description=None,
        default_branch=None,
        user=user,
        db=db,
    )
