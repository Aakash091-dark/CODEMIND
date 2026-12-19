from datetime import datetime
from typing import Annotated
from uuid import UUID

from typing import Literal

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


class AuthResponse(BaseModel):
    user: UserResponse


class TokenResponse(AuthResponse):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


class MessageResponse(BaseModel):
    message: str
