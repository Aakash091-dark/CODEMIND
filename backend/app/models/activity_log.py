"""Activity log model for audit trail and user action tracking."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, Uuid
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ActivityLog(Base):
    """
    Comprehensive activity log for all user actions.
    Provides audit trail and debugging capabilities.
    """
    __tablename__ = "activity_logs"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    user_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Action details
    action_type: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True,
    )
    action_category: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        index=True,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Context
    repository_id: Mapped[str | None] = mapped_column(
        String(128),
        nullable=True,
        index=True,
    )
    repository_name: Mapped[str | None] = mapped_column(String(512), nullable=True)
    
    # Request details
    endpoint: Mapped[str | None] = mapped_column(String(256), nullable=True)
    method: Mapped[str | None] = mapped_column(String(16), nullable=True)
    
    # Result
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="success",
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Additional metadata (JSON for flexibility) - renamed to avoid conflict with SQLAlchemy metadata
    extra_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    
    # Performance tracking
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    def __repr__(self) -> str:
        return f"<ActivityLog {self.action_type} - {self.status}>"


# Action type constants for consistency
class ActionType:
    """Constants for action types."""
    
    # Repository actions
    REPO_IMPORT_GITHUB = "repo_import_github"
    REPO_IMPORT_ZIP = "repo_import_zip"
    REPO_IMPORT_URL = "repo_import_url"
    REPO_DELETE = "repo_delete"
    REPO_VIEW = "repo_view"
    
    # Analysis actions
    ANALYSIS_RUN = "analysis_run"
    ANALYSIS_VIEW = "analysis_view"
    ANALYSIS_FIX_SUGGEST = "analysis_fix_suggest"
    
    # AI assistant actions
    AI_CHAT_QUERY = "ai_chat_query"
    AI_CODE_EXPLAIN = "ai_code_explain"
    
    # Test actions
    TEST_GENERATE = "test_generate"
    TEST_RUN = "test_run"
    TEST_VIEW = "test_view"
    
    # Symbol actions
    SYMBOLS_PARSE = "symbols_parse"
    SYMBOLS_VIEW = "symbols_view"
    
    # Dependency actions
    DEPENDENCY_GRAPH = "dependency_graph"
    
    # Auth actions
    USER_SIGNUP = "user_signup"
    USER_SIGNIN = "user_signin"
    USER_SIGNOUT = "user_signout"
    
    # GitHub actions
    GITHUB_CONNECT = "github_connect"
    GITHUB_DISCONNECT = "github_disconnect"
    GITHUB_REPOS_LIST = "github_repos_list"


class ActionCategory:
    """Constants for action categories."""
    
    AUTHENTICATION = "authentication"
    REPOSITORY = "repository"
    ANALYSIS = "analysis"
    AI_ASSISTANT = "ai_assistant"
    TESTING = "testing"
    CODE_INTELLIGENCE = "code_intelligence"
    GITHUB = "github"
    SYSTEM = "system"
