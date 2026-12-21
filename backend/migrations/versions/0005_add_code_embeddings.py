"""Add code embeddings table with pgvector support.

Revision ID: 0005
Revises: 0004
Create Date: 2024-12-22

"""
import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects.postgresql import UUID

revision = "0005"
down_revision = "0004_add_user_github_oauth_app"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable pgvector extension
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    
    # Create code_embeddings table
    op.create_table(
        "code_embeddings",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("repository_id", sa.String(128), nullable=False, index=True),
        sa.Column("file_path", sa.String(1024), nullable=False),
        sa.Column("symbol_name", sa.String(255), nullable=True),
        sa.Column("symbol_kind", sa.String(32), nullable=True),
        sa.Column("start_line", sa.Integer(), nullable=True),
        sa.Column("end_line", sa.Integer(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(384), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
    )
    
    # Create index for vector similarity search
    op.execute(
        "CREATE INDEX idx_code_embeddings_vector ON code_embeddings "
        "USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)"
    )
    
    # Create composite index for repository lookups
    op.create_index(
        "idx_code_embeddings_repo_path",
        "code_embeddings",
        ["repository_id", "file_path"],
    )


def downgrade() -> None:
    op.drop_index("idx_code_embeddings_repo_path", table_name="code_embeddings")
    op.execute("DROP INDEX IF EXISTS idx_code_embeddings_vector")
    op.drop_table("code_embeddings")
    op.execute("DROP EXTENSION IF EXISTS vector")
