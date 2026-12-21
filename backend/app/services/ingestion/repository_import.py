from dataclasses import dataclass
from io import BytesIO
from pathlib import PurePosixPath
from urllib.parse import quote, unquote, urlparse
from zipfile import BadZipFile, ZipFile, ZipInfo

import httpx

MAX_ARCHIVE_BYTES = 25 * 1024 * 1024
MAX_TOTAL_FILE_BYTES = 50 * 1024 * 1024
MAX_FILE_BYTES = 1024 * 1024
MAX_ARCHIVE_ENTRIES = 5000


class RepositoryImportError(Exception):
    def __init__(self, message: str, status_code: int = 422) -> None:
        super().__init__(message)
        self.status_code = status_code


@dataclass(frozen=True)
class RepositoryFileContent:
    path: str
    content: str
    size_bytes: int


@dataclass(frozen=True)
class RepositoryArchive:
    files: list[RepositoryFileContent]
    skipped_files: int


@dataclass(frozen=True)
class PublicRepositoryImport:
    name: str
    full_name: str
    source_url: str
    description: str | None
    default_branch: str
    archive: RepositoryArchive


def normalize_public_github_url(repository_url: str) -> tuple[str, str, str]:
    try:
        parsed = urlparse(repository_url.strip())
        if (
            parsed.scheme != "https"
            or parsed.hostname is None
            or parsed.hostname.lower() != "github.com"
            or parsed.username is not None
            or parsed.password is not None
            or parsed.port not in (None, 443)
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError
    except ValueError:
        raise RepositoryImportError(
            "Enter a public GitHub repository URL such as https://github.com/owner/repository."
        ) from None

    parts = [unquote(part) for part in parsed.path.strip("/").split("/") if part]
    if len(parts) != 2:
        raise RepositoryImportError(
            "Use the repository's main GitHub URL, not a file, branch, or pull-request URL."
        )
    owner, repository = parts
    if (
        not owner
        or not repository
        or any(character in owner + repository for character in "/\\\x00")
    ):
        raise RepositoryImportError("The GitHub repository URL is invalid.")
    if repository.lower().endswith(".git"):
        repository = repository[:-4]
    if not owner or not repository:
        raise RepositoryImportError("The GitHub repository URL is invalid.")

    normalized_url = f"https://github.com/{quote(owner, safe='-._~')}/{quote(repository, safe='-._~')}"
    return owner, repository, normalized_url


def _validate_zip_path(info: ZipInfo) -> str:
    raw_path = info.filename.replace("\\", "/")
    path = PurePosixPath(raw_path)
    if (
        not raw_path
        or path.is_absolute()
        or any(part in {"", ".", ".."} for part in path.parts)
        or (path.parts and ":" in path.parts[0])
    ):
        raise RepositoryImportError("The ZIP contains an unsafe file path.")
    return path.as_posix()


def parse_repository_archive(archive_bytes: bytes) -> RepositoryArchive:
    if len(archive_bytes) > MAX_ARCHIVE_BYTES:
        raise RepositoryImportError(
            "ZIP files must be 25 MB or smaller.", status_code=413
        )
    try:
        archive = ZipFile(BytesIO(archive_bytes))
    except (BadZipFile, OSError):
        raise RepositoryImportError("The uploaded file is not a valid ZIP archive.") from None

    with archive:
        entries = archive.infolist()
        if len(entries) > MAX_ARCHIVE_ENTRIES:
            raise RepositoryImportError(
                "ZIP archives may contain at most 5,000 entries.", status_code=413
            )

        file_entries = [entry for entry in entries if not entry.is_dir()]
        advertised_total = sum(entry.file_size for entry in file_entries)
        if advertised_total > MAX_TOTAL_FILE_BYTES:
            raise RepositoryImportError(
                "The uncompressed repository must be 50 MB or smaller.",
                status_code=413,
            )

        normalized_paths = {
            entry: _validate_zip_path(entry)
            for entry in file_entries
        }
        paths = list(normalized_paths.values())
        if len(paths) != len(set(paths)):
            raise RepositoryImportError("The ZIP contains duplicate file paths.")
        first_parts = {PurePosixPath(path).parts[0] for path in normalized_paths.values()}
        strip_root = len(first_parts) == 1 and all(
            len(PurePosixPath(path).parts) > 1
            for path in normalized_paths.values()
        )
        root = next(iter(first_parts), None) if strip_root else None

        files: list[RepositoryFileContent] = []
        skipped_files = 0
        actual_total = 0
        for entry, normalized_path in normalized_paths.items():
            path_parts = PurePosixPath(normalized_path).parts
            relative_path = PurePosixPath(*path_parts[1:]) if root else PurePosixPath(normalized_path)
            if not relative_path.parts:
                skipped_files += 1
                continue

            mode = (entry.external_attr >> 16) & 0xFFFF
            if mode & 0o170000 == 0o120000:
                raise RepositoryImportError("The ZIP contains a symbolic link.")

            if entry.file_size > MAX_FILE_BYTES:
                skipped_files += 1
                continue

            try:
                with archive.open(entry) as source:
                    content_bytes = source.read(MAX_FILE_BYTES + 1)
            except (BadZipFile, OSError, RuntimeError):
                raise RepositoryImportError(
                    "The ZIP contains a damaged or unreadable file."
                ) from None
            actual_total += len(content_bytes)
            if actual_total > MAX_TOTAL_FILE_BYTES:
                raise RepositoryImportError(
                    "The uncompressed repository must be 50 MB or smaller.",
                    status_code=413,
                )
            if len(content_bytes) > MAX_FILE_BYTES:
                skipped_files += 1
                continue
            try:
                content = content_bytes.decode("utf-8")
            except UnicodeDecodeError:
                skipped_files += 1
                continue
            if "\x00" in content:
                skipped_files += 1
                continue

            files.append(
                RepositoryFileContent(
                    path=relative_path.as_posix(),
                    content=content,
                    size_bytes=len(content_bytes),
                )
            )

        if not files:
            raise RepositoryImportError(
                "The archive contains no readable text files to import."
            )
        return RepositoryArchive(files=files, skipped_files=skipped_files)


def import_public_github_repository(repository_url: str) -> PublicRepositoryImport:
    owner, repository, normalized_url = normalize_public_github_url(repository_url)
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "CODEMIND",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    try:
        with httpx.Client(timeout=20.0, follow_redirects=False) as client:
            metadata_response = client.get(
                f"https://api.github.com/repos/{quote(owner, safe='-._~')}/{quote(repository, safe='-._~')}",
                headers=headers,
            )
            if metadata_response.status_code == 404:
                raise RepositoryImportError(
                    "The repository was not found or is private. Use a public repository URL or connect GitHub.",
                    status_code=404,
                )
            metadata_response.raise_for_status()
            metadata = metadata_response.json()
            if (
                not isinstance(metadata, dict)
                or not isinstance(metadata.get("default_branch"), str)
                or not isinstance(metadata.get("full_name"), str)
            ):
                raise RepositoryImportError(
                    "GitHub returned invalid repository metadata.", status_code=502
                )
            branch = metadata["default_branch"]

            archive_response = client.get(
                "https://api.github.com/repos/"
                f"{quote(owner, safe='-._~')}/{quote(repository, safe='-._~')}/zipball/"
                f"{quote(branch, safe='')}",
                headers={**headers, "Accept": "application/vnd.github+json"},
            )
            if archive_response.status_code not in {301, 302, 303, 307, 308}:
                archive_response.raise_for_status()
                raise RepositoryImportError(
                    "GitHub did not provide a downloadable repository archive.",
                    status_code=502,
                )

            location = archive_response.headers.get("location")
            if not location:
                raise RepositoryImportError(
                    "GitHub returned an invalid archive redirect.", status_code=502
                )
            download_url = urlparse(location)
            if (
                download_url.scheme != "https"
                or download_url.hostname != "codeload.github.com"
                or download_url.port not in (None, 443)
            ):
                raise RepositoryImportError(
                    "GitHub returned an untrusted archive location.", status_code=502
                )

            with client.stream("GET", location, headers={"User-Agent": "CODEMIND"}) as response:
                response.raise_for_status()
                archive_bytes = bytearray()
                for chunk in response.iter_bytes():
                    archive_bytes.extend(chunk)
                    if len(archive_bytes) > MAX_ARCHIVE_BYTES:
                        raise RepositoryImportError(
                            "GitHub repository archives must be 25 MB or smaller.",
                            status_code=413,
                        )
    except RepositoryImportError:
        raise
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 403:
            raise RepositoryImportError(
                "GitHub's public API rate limit was reached. Try again later.",
                status_code=429,
            ) from None
        raise RepositoryImportError(
            f"GitHub could not provide this repository (HTTP {exc.response.status_code}).",
            status_code=502,
        ) from None
    except (httpx.RequestError, ValueError):
        raise RepositoryImportError(
            "Could not download the public GitHub repository. Check the backend network and try again.",
            status_code=502,
        ) from None

    archive = parse_repository_archive(bytes(archive_bytes))
    return PublicRepositoryImport(
        name=repository,
        full_name=metadata["full_name"],
        source_url=normalized_url,
        description=metadata.get("description"),
        default_branch=branch,
        archive=archive,
    )
