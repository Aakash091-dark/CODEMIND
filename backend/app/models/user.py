from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, Boolean, DateTime, String, Text, Uuid, false, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(80))
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=lambda: datetime.now(UTC),
    )
    github_connected: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )
    github_login: Mapped[str | None] = mapped_column(String(255), nullable=True)
    github_user_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    github_access_token_encrypted: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    github_connected_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    github_oauth_client_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    github_oauth_client_secret_encrypted: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    github_oauth_state_hash: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )
    github_oauth_state_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
