"""History and activity log endpoints for retrieving persisted data."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.activity_log import ActivityLog
from app.models.analysis_run import AnalysisRun
from app.models.test_run import TestRun
from app.models.user import User
from app.schemas.intelligence import (
    ActivityLogEntry,
    ActivityLogListResponse,
    AnalysisHistoryResponse,
    AnalysisRunDetail,
    AnalysisRunSummary,
    TestHistoryResponse,
    TestRunDetail,
    TestRunSummary,
)

router = APIRouter(prefix="/history", tags=["history & logs"])


@router.get("/analysis", response_model=AnalysisHistoryResponse)
def get_analysis_history(
    repository_id: str | None = Query(None, description="Filter by repository ID"),
    limit: int = Query(20, ge=1, le=100, description="Number of results"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisHistoryResponse:
    """Get analysis run history for the current user."""
    
    query = select(AnalysisRun).where(AnalysisRun.user_id == user.id)
    
    if repository_id:
        query = query.where(AnalysisRun.repository_id == repository_id)
    
    # Get total count
    total = db.scalar(
        select(func.count()).select_from(query.subquery())
    )
    
    # Get paginated results
    query = query.order_by(desc(AnalysisRun.created_at)).limit(limit).offset(offset)
    results = db.execute(query).scalars().all()
    
    analyses = [
        AnalysisRunSummary(
            id=str(run.id),
            repository_id=run.repository_id,
            repository_name=run.repository_name,
            total_findings=run.total_findings,
            files_scanned=run.files_scanned,
            has_ai_assessment=run.ai_assessment is not None,
            created_at=run.created_at.isoformat(),
        )
        for run in results
    ]
    
    return AnalysisHistoryResponse(
        analyses=analyses,
        total=total,
        has_more=(offset + len(analyses)) < total,
    )


@router.get("/analysis/{run_id}", response_model=AnalysisRunDetail)
def get_analysis_detail(
    run_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisRunDetail:
    """Get detailed analysis run results."""
    
    run = db.get(AnalysisRun, run_id)
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis run not found",
        )
    
    if run.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    return AnalysisRunDetail(
        id=str(run.id),
        repository_id=run.repository_id,
        repository_name=run.repository_name,
        source_type=run.source_type,
        scope=run.scope,
        files_scanned=run.files_scanned,
        total_findings=run.total_findings,
        findings=run.findings,
        tools=run.tools,
        ai_assessment=run.ai_assessment,
        duration_seconds=run.duration_seconds,
        created_at=run.created_at.isoformat(),
    )


@router.get("/tests", response_model=TestHistoryResponse)
def get_test_history(
    repository_id: str | None = Query(None, description="Filter by repository ID"),
    limit: int = Query(20, ge=1, le=100, description="Number of results"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TestHistoryResponse:
    """Get test run history for the current user."""
    
    query = select(TestRun).where(TestRun.user_id == user.id)
    
    if repository_id:
        query = query.where(TestRun.repository_id == repository_id)
    
    # Get total count
    total = db.scalar(
        select(func.count()).select_from(query.subquery())
    )
    
    # Get paginated results
    query = query.order_by(desc(TestRun.created_at)).limit(limit).offset(offset)
    results = db.execute(query).scalars().all()
    
    tests = [
        TestRunSummary(
            id=str(run.id),
            repository_id=run.repository_id,
            repository_name=run.repository_name,
            source_path=run.source_path,
            source_symbol=run.source_symbol,
            executed=run.executed,
            passed=run.passed,
            coverage_percent=run.coverage_percent,
            created_at=run.created_at.isoformat(),
        )
        for run in results
    ]
    
    return TestHistoryResponse(
        tests=tests,
        total=total,
        has_more=(offset + len(tests)) < total,
    )


@router.get("/tests/{run_id}", response_model=TestRunDetail)
def get_test_detail(
    run_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TestRunDetail:
    """Get detailed test run results."""
    
    run = db.get(TestRun, run_id)
    
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test run not found",
        )
    
    if run.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    return TestRunDetail(
        id=str(run.id),
        repository_id=run.repository_id,
        repository_name=run.repository_name,
        source_type=run.source_type,
        source_path=run.source_path,
        source_symbol=run.source_symbol,
        instructions=run.instructions,
        test_code=run.test_code,
        model_used=run.model_used,
        executed=run.executed,
        exit_code=run.exit_code,
        output=run.output,
        coverage_percent=run.coverage_percent,
        passed=run.passed,
        generation_time_seconds=run.generation_time_seconds,
        execution_time_seconds=run.execution_time_seconds,
        created_at=run.created_at.isoformat(),
        executed_at=run.executed_at.isoformat() if run.executed_at else None,
    )


@router.get("/activity", response_model=ActivityLogListResponse)
def get_activity_logs(
    action_category: str | None = Query(None, description="Filter by category"),
    repository_id: str | None = Query(None, description="Filter by repository ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ActivityLogListResponse:
    """Get activity logs for the current user."""
    
    query = select(ActivityLog).where(ActivityLog.user_id == user.id)
    
    if action_category:
        query = query.where(ActivityLog.action_category == action_category)
    
    if repository_id:
        query = query.where(ActivityLog.repository_id == repository_id)
    
    # Get total count
    total = db.scalar(
        select(func.count()).select_from(query.subquery())
    )
    
    # Get paginated results
    offset = (page - 1) * page_size
    query = query.order_by(desc(ActivityLog.created_at)).limit(page_size).offset(offset)
    results = db.execute(query).scalars().all()
    
    logs = [
        ActivityLogEntry(
            id=str(log.id),
            action_type=log.action_type,
            action_category=log.action_category,
            description=log.description,
            repository_id=log.repository_id,
            repository_name=log.repository_name,
            endpoint=log.endpoint,
            method=log.method,
            status=log.status,
            error_message=log.error_message,
            metadata=log.extra_metadata,  # Use extra_metadata attribute
            duration_ms=log.duration_ms,
            created_at=log.created_at.isoformat(),
        )
        for log in results
    ]
    
    return ActivityLogListResponse(
        logs=logs,
        total=total,
        page=page,
        page_size=page_size,
        has_more=(offset + len(logs)) < total,
    )
