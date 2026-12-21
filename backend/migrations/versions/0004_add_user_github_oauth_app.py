"""Store each user's encrypted GitHub OAuth App credentials.

Revision ID: 0004_add_user_github_oauth_app
Revises: 0003_add_repository_imports
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004_add_user_github_oauth_app"
down_revision: str | None = "0003_add_repository_imports"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("github_oauth_client_id", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "users",
        sa.Column("github_oauth_client_secret_encrypted", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("users", "github_oauth_client_secret_encrypted")
    op.drop_column("users", "github_oauth_client_id")
