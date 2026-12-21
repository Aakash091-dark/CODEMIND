"""Persist repositories imported by URL or ZIP.

Revision ID: 0003_add_repository_imports
Revises: 0002_add_github_oauth
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003_add_repository_imports"
down_revision: str | None = "0002_add_github_oauth"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "imported_repositories",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_user_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=511), nullable=False),
        sa.Column("source_type", sa.String(length=24), nullable=False),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("default_branch", sa.String(length=255), nullable=True),
        sa.Column("file_count", sa.Integer(), nullable=False),
        sa.Column("total_size_bytes", sa.BigInteger(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["owner_user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_imported_repositories_owner_user_id",
        "imported_repositories",
        ["owner_user_id"],
    )
    op.create_index(
        "uq_imported_repositories_owner_source_url",
        "imported_repositories",
        ["owner_user_id", "source_url"],
        unique=True,
    )
    op.create_table(
        "imported_repository_files",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("repository_id", sa.Uuid(), nullable=False),
        sa.Column("path", sa.Text(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["repository_id"],
            ["imported_repositories.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_imported_repository_files_repository_id",
        "imported_repository_files",
        ["repository_id"],
    )
    op.create_index(
        "uq_imported_repository_files_repo_path",
        "imported_repository_files",
        ["repository_id", "path"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        "uq_imported_repository_files_repo_path",
        table_name="imported_repository_files",
    )
    op.drop_index(
        "ix_imported_repository_files_repository_id",
        table_name="imported_repository_files",
    )
    op.drop_table("imported_repository_files")
    op.drop_index(
        "uq_imported_repositories_owner_source_url",
        table_name="imported_repositories",
    )
    op.drop_index(
        "ix_imported_repositories_owner_user_id",
        table_name="imported_repositories",
    )
    op.drop_table("imported_repositories")
