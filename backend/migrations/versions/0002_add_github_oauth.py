"""Persist GitHub OAuth connection status and encrypted credentials.

Revision ID: 0002_add_github_oauth
Revises: 0001_create_users
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_add_github_oauth"
down_revision: str | None = "0001_create_users"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "github_connected",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
    )
    op.add_column("users", sa.Column("github_login", sa.String(length=255)))
    op.add_column("users", sa.Column("github_user_id", sa.BigInteger()))
    op.add_column("users", sa.Column("github_access_token_encrypted", sa.Text()))
    op.add_column(
        "users",
        sa.Column("github_connected_at", sa.DateTime(timezone=True)),
    )
    op.add_column("users", sa.Column("github_oauth_state_hash", sa.String(length=64)))
    op.add_column(
        "users",
        sa.Column(
            "github_oauth_state_expires_at",
            sa.DateTime(timezone=True),
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "github_oauth_state_expires_at")
    op.drop_column("users", "github_oauth_state_hash")
    op.drop_column("users", "github_connected_at")
    op.drop_column("users", "github_access_token_encrypted")
    op.drop_column("users", "github_user_id")
    op.drop_column("users", "github_login")
    op.drop_column("users", "github_connected")
