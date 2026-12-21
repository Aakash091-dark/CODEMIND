"""Activity logging service for audit trail and user action tracking."""

import logging
import time
from contextlib import contextmanager
from typing import Any, Generator

from sqlalchemy.orm import Session

from app.models.activity_log import ActionCategory, ActionType, ActivityLog
from app.models.user import User

logger = logging.getLogger(__name__)


class ActivityLogger:
    """Service for logging user activities to database."""
    
    def __init__(self, db: Session, user: User) -> None:
        self.db = db
        self.user = user
    
    def log(
        self,
        action_type: str,
        action_category: str,
        description: str,
        *,
        repository_id: str | None = None,
        repository_name: str | None = None,
        endpoint: str | None = None,
        method: str | None = None,
        status: str = "success",
        error_message: str | None = None,
        metadata: dict[str, Any] | None = None,
        duration_ms: int | None = None,
    ) -> ActivityLog:
        """
        Log a user activity.
        
        Args:
            action_type: Type of action (use ActionType constants)
            action_category: Category (use ActionCategory constants)
            description: Human-readable description
            repository_id: Optional repository identifier
            repository_name: Optional repository name
            endpoint: Optional API endpoint
            method: Optional HTTP method
            status: Status (success, error, warning)
            error_message: Optional error message
            metadata: Optional additional metadata
            duration_ms: Optional duration in milliseconds
            
        Returns:
            Created ActivityLog record
        """
        try:
            log_entry = ActivityLog(
                user_id=self.user.id,
                action_type=action_type,
                action_category=action_category,
                description=description,
                repository_id=repository_id,
                repository_name=repository_name,
                endpoint=endpoint,
                method=method,
                status=status,
                error_message=error_message,
                extra_metadata=metadata,  # Use extra_metadata attribute
                duration_ms=duration_ms,
            )
            
            self.db.add(log_entry)
            self.db.commit()
            self.db.refresh(log_entry)
            
            return log_entry
            
        except Exception as exc:
            logger.error(f"Failed to log activity: {exc}")
            self.db.rollback()
            # Don't raise - logging failures shouldn't break the app
            return None
    
    @contextmanager
    def log_action(
        self,
        action_type: str,
        action_category: str,
        description: str,
        **kwargs: Any,
    ) -> Generator[dict[str, Any], None, None]:
        """
        Context manager for logging actions with automatic timing and error capture.
        
        Usage:
            with activity_logger.log_action(
                ActionType.ANALYSIS_RUN,
                ActionCategory.ANALYSIS,
                "Running code analysis",
                repository_id="repo_123",
            ) as ctx:
                # Do work here
                result = analyze_code()
                ctx["metadata"] = {"findings": len(result)}
        
        Args:
            action_type: Type of action
            action_category: Category
            description: Description
            **kwargs: Additional log parameters
            
        Yields:
            Context dict for adding metadata during execution
        """
        start_time = time.time()
        context = {"metadata": kwargs.get("metadata", {})}
        status = "success"
        error_message = None
        
        try:
            yield context
        except Exception as exc:
            status = "error"
            error_message = str(exc)[:1000]  # Limit error message length
            raise  # Re-raise the exception
        finally:
            duration_ms = int((time.time() - start_time) * 1000)
            
            self.log(
                action_type=action_type,
                action_category=action_category,
                description=description,
                status=status,
                error_message=error_message,
                duration_ms=duration_ms,
                metadata=context.get("metadata"),
                **{k: v for k, v in kwargs.items() if k != "metadata"},
            )


def get_activity_logger(db: Session, user: User) -> ActivityLogger:
    """Factory function to create activity logger."""
    return ActivityLogger(db, user)
