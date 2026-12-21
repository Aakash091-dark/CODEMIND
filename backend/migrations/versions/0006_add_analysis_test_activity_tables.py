"""Add analysis runs, test runs, and activity logs tables.

Revision ID: 0006
Revises: 0005
Create Date: 2024-12-22

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSON


revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create analysis_runs table
    op.create_table(
        "analysis_runs",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", UUID(as_uuid=True), nullable=False),
        sa.Column("repository_id", sa.String(128), nullable=False),
        sa.Column("repository_name", sa.String(512), nullable=False),
        sa.Column("source_type", sa.String(32), nullable=False),
        sa.Column("scope", sa.String(32), nullable=False),
        sa.Column("files_scanned", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_findings", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("findings", JSON, nullable=False, server_default="[]"),
        sa.Column("tools", JSON, nullable=False, server_default="[]"),
        sa.Column("ai_assessment", JSON, nullable=True),
        sa.Column("duration_seconds", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    
    op.create_index("idx_analysis_runs_user", "analysis_runs", ["user_id"])
    op.create_index("idx_analysis_runs_repo", "analysis_runs", ["repository_id"])
    op.create_index("idx_analysis_runs_created", "analysis_runs", ["created_at"])
    
    # Create test_runs table
    op.create_table(
        "test_runs",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", UUID(as_uuid=True), nullable=False),
        sa.Column("repository_id", sa.String(128), nullable=False),
        sa.Column("repository_name", sa.String(512), nullable=False),
        sa.Column("source_type", sa.String(32), nullable=False),
        sa.Column("source_path", sa.String(1024), nullable=False),
        sa.Column("source_symbol", sa.String(255), nullable=False),
        sa.Column("instructions", sa.Text(), nullable=False),
        sa.Column("test_code", sa.Text(), nullable=False),
        sa.Column("model_used", sa.String(64), nullable=False),
        sa.Column("executed", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("exit_code", sa.Integer(), nullable=True),
        sa.Column("output", sa.Text(), nullable=True),
        sa.Column("coverage_percent", sa.Float(), nullable=True),
        sa.Column("passed", sa.Boolean(), nullable=True),
        sa.Column("generation_time_seconds", sa.Float(), nullable=True),
        sa.Column("execution_time_seconds", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.Column("executed_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    
    op.create_index("idx_test_runs_user", "test_runs", ["user_id"])
    op.create_index("idx_test_runs_repo", "test_runs", ["repository_id"])
    op.create_index("idx_test_runs_created", "test_runs", ["created_at"])
    
    # Create activity_logs table
    op.create_table(
        "activity_logs",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", UUID(as_uuid=True), nullable=False),
        sa.Column("action_type", sa.String(64), nullable=False),
        sa.Column("action_category", sa.String(32), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("repository_id", sa.String(128), nullable=True),
        sa.Column("repository_name", sa.String(512), nullable=True),
        sa.Column("endpoint", sa.String(256), nullable=True),
        sa.Column("method", sa.String(16), nullable=True),
        sa.Column("status", sa.String(32), nullable=False, server_default="'success'"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("metadata", JSON, nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    
    op.create_index("idx_activity_logs_user", "activity_logs", ["user_id"])
    op.create_index("idx_activity_logs_action_type", "activity_logs", ["action_type"])
    op.create_index("idx_activity_logs_category", "activity_logs", ["action_category"])
    op.create_index("idx_activity_logs_repo", "activity_logs", ["repository_id"])
    op.create_index("idx_activity_logs_created", "activity_logs", ["created_at"])


def downgrade() -> None:
    op.drop_index("idx_activity_logs_created", table_name="activity_logs")
    op.drop_index("idx_activity_logs_repo", table_name="activity_logs")
    op.drop_index("idx_activity_logs_category", table_name="activity_logs")
    op.drop_index("idx_activity_logs_action_type", table_name="activity_logs")
    op.drop_index("idx_activity_logs_user", table_name="activity_logs")
    op.drop_table("activity_logs")
    
    op.drop_index("idx_test_runs_created", table_name="test_runs")
    op.drop_index("idx_test_runs_repo", table_name="test_runs")
    op.drop_index("idx_test_runs_user", table_name="test_runs")
    op.drop_table("test_runs")
    
    op.drop_index("idx_analysis_runs_created", table_name="analysis_runs")
    op.drop_index("idx_analysis_runs_repo", table_name="analysis_runs")
    op.drop_index("idx_analysis_runs_user", table_name="analysis_runs")
    op.drop_table("analysis_runs")
