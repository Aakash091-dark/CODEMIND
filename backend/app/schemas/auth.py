from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints

DisplayName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Password = Annotated[str, StringConstraints(min_length=12, max_length=128)]


class SignUpRequest(BaseModel):
    display_name: DisplayName
    email: EmailStr
    password: Password


class SignInRequest(BaseModel):
    email: EmailStr
    password: Annotated[str, StringConstraints(min_length=1, max_length=128)]


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    display_name: str
    created_at: datetime
    github_connected: bool
    github_login: str | None
    github_connected_at: datetime | None


class AuthResponse(BaseModel):
    user: UserResponse


class TokenResponse(AuthResponse):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


class MessageResponse(BaseModel):
    message: str


class GitHubConnectResponse(BaseModel):
    authorization_url: str


class GitHubOAuthConfigurationRequest(BaseModel):
    client_id: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
    ]
    client_secret: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=512),
    ]


class GitHubOAuthConfigurationResponse(BaseModel):
    configured: bool
    redirect_uri: str
    homepage_url: str


class GitHubRepositoryResponse(BaseModel):
    id: int
    name: str
    full_name: str
    owner: str
    branch_count: int
    private: bool
    html_url: str
    description: str | None
    language: str | None
    default_branch: str
    created_at: datetime
    updated_at: datetime
    pushed_at: datetime | None


class GitHubRepositoriesResponse(BaseModel):
    connected: bool
    github_login: str | None
    repositories: list[GitHubRepositoryResponse]


class PublicRepositoryImportRequest(BaseModel):
    repository_url: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=2048),
    ]


class ImportedRepositoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    full_name: str
    source_type: Literal["public_url", "zip"]
    source_url: str | None
    description: str | None
    default_branch: str | None
    file_count: int
    total_size_bytes: int
    created_at: datetime


class ImportedRepositoryListResponse(BaseModel):
    repositories: list[ImportedRepositoryResponse]


class RepositoryImportResponse(BaseModel):
    repository: ImportedRepositoryResponse
    files_imported: int
    files_skipped: int
