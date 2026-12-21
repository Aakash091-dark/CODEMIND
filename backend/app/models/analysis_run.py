"""Analysis run model for persisting code analysis results."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, Uuid
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class AnalysisRun(Base):
    """
    Stores code analysis results for a repository.
    One run per repository per analysis execution.
    """
    __tablename__ = "analysis_runs"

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
    repository_id: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        index=True,
    )
    repository_name: Mapped[str] = mapped_column(String(512), nullable=False)
    source_type: Mapped[str] = mapped_column(String(32), nullable=False)
    
    # Analysis metadata
    scope: Mapped[str] = mapped_column(String(32), nullable=False)
    files_scanned: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # Findings data (JSON array of finding objects)
    findings: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    
    # Tool statuses (JSON array of tool status objects)
    tools: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    
    # AI assessment (optional)
    ai_assessment: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    
    # Timing
    duration_seconds: Mapped[float | None] = mapped_column(nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    def __repr__(self) -> str:
        return f"<AnalysisRun {self.repository_name} - {self.total_findings} findings>"
