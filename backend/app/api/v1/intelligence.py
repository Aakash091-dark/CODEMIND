import ast
import time
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.activity_log import ActionCategory, ActionType
from app.models.analysis_run import AnalysisRun
from app.models.test_run import TestRun
from app.models.user import User
from app.schemas.intelligence import (
    AnalysisRequest,
    AnalysisResponse,
    AssistantChatRequest,
    AssistantChatResponse,
    FixSuggestionRequest,
    FixSuggestionResponse,
    LLMHealthResponse,
    RepositoryCitation,
    RepositorySymbolResponse,
    RepositorySymbolsRequest,
    RepositorySymbolsResponse,
    TestGenerationRequest,
    TestGenerationResponse,
    TestRunRequest,
    TestRunResponse,
)
from app.services.ingestion.repository_source import (
    RepositorySourceError,
    load_repository_source,
)
from app.services.intelligence import suggest_fix
from app.services.intelligence_service import (
    analyze_repository,
    answer_repository_question,
    dependency_graph,
    generate_tests,
    parse_repository_files,
    repository_symbols,
)
from app.services.llm import LLMServiceError, get_language_model_provider
from app.services.logging import get_activity_logger
from app.services.test_generation.sandbox import (
    TestSandboxError,
    run_generated_tests,
)

router = APIRouter(prefix="/intelligence", tags=["code intelligence"])


def _load_source(payload, user: User, db: Session):
    try:
        return load_repository_source(
            payload.repository_id,
            payload.source_type,
            user,
            db,
        )
    except RepositorySourceError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
        ) from exc


@router.post("/symbols", response_model=RepositorySymbolsResponse)
def repository_symbols_endpoint(
    payload: RepositorySymbolsRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RepositorySymbolsResponse:
    source = _load_source(payload, user, db)
    parsed = parse_repository_files(source.files)
    return RepositorySymbolsResponse(
        repository_id=source.id,
        full_name=source.full_name,
        symbols=[
            RepositorySymbolResponse.model_validate(symbol)
            for symbol in repository_symbols(parsed)
        ],
        syntax_errors=parsed.syntax_errors,
        python_files=sum(file.path.endswith(".py") for file in source.files),
    )


@router.post("/analysis", response_model=AnalysisResponse)
def analyze_repository_endpoint(
    payload: AnalysisRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisResponse:
    source = _load_source(payload, user, db)
    
    # Create activity logger
    activity_logger = get_activity_logger(db, user)
    
    start_time = time.time()
    
    try:
        with activity_logger.log_action(
            ActionType.ANALYSIS_RUN,
            ActionCategory.ANALYSIS,
            f"Running code analysis on {source.full_name}",
            repository_id=source.id,
            repository_name=source.full_name,
        ) as ctx:
            # Use AI-enhanced analysis if use_ai flag is provided
            use_ai = getattr(payload, 'use_ai', False)
            result = analyze_repository(source.files, use_ai=use_ai)
            
            duration = time.time() - start_time
            
            # Persist analysis results
            analysis_run = AnalysisRun(
                user_id=user.id,
                repository_id=source.id,
                repository_name=source.full_name,
                source_type=payload.source_type,
                scope=result.get("scope", "python"),
                files_scanned=result.get("files_scanned", 0),
                total_findings=len(result.get("findings", [])),
                findings=result.get("findings", []),
                tools=result.get("tools", []),
                ai_assessment=result.get("ai_assessment"),
                duration_seconds=duration,
            )
            
            db.add(analysis_run)
            db.commit()
            db.refresh(analysis_run)
            
            # Add metadata to activity log
            ctx["metadata"] = {
                "analysis_run_id": str(analysis_run.id),
                "total_findings": analysis_run.total_findings,
                "files_scanned": analysis_run.files_scanned,
                "use_ai": use_ai,
            }
            
            result["repository_id"] = source.id
            result["full_name"] = source.full_name
            
            return AnalysisResponse.model_validate(result)
            
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc


@router.post("/dependencies")
def repository_dependency_graph(
    payload: RepositorySymbolsRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    source = _load_source(payload, user, db)
    parsed = parse_repository_files(source.files)
    graph = dependency_graph(source.files, parsed)
    return {
        "repository_id": source.id,
        "full_name": source.full_name,
        **graph,
    }


@router.post("/chat", response_model=AssistantChatResponse)
def repository_chat(
    payload: AssistantChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssistantChatResponse:
    source = _load_source(payload, user, db)
    parsed = parse_repository_files(source.files)
    
    # Create activity logger
    activity_logger = get_activity_logger(db, user)
    
    try:
        with activity_logger.log_action(
            ActionType.AI_CHAT_QUERY,
            ActionCategory.AI_ASSISTANT,
            f"AI chat query on {source.full_name}",
            repository_id=source.id,
            repository_name=source.full_name,
        ) as ctx:
            # Use RAG-enhanced retrieval
            answer, model, citations = answer_repository_question(
                payload.question,
                source.files,
                parsed,
                reasoning=payload.reasoning,
                use_rag=True,
                db=db,
                repository_id=source.id,
            )
            
            # Add metadata
            ctx["metadata"] = {
                "question_length": len(payload.question),
                "answer_length": len(answer),
                "citations_count": len(citations),
                "model": model,
                "reasoning": payload.reasoning,
            }
            
            return AssistantChatResponse(
                answer=answer,
                model=model,
                citations=[
                    RepositoryCitation.model_validate(citation)
                    for citation in citations
                ],
            )
            
    except LLMServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.post("/tests/generate", response_model=TestGenerationResponse)
def generate_repository_tests(
    payload: TestGenerationRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TestGenerationResponse:
    source = _load_source(payload, user, db)
    parsed = parse_repository_files(source.files)
    
    # Create activity logger
    activity_logger = get_activity_logger(db, user)
    
    start_time = time.time()
    
    try:
        with activity_logger.log_action(
            ActionType.TEST_GENERATE,
            ActionCategory.TESTING,
            f"Generating tests for {payload.path}:{payload.symbol_name}",
            repository_id=source.id,
            repository_name=source.full_name,
        ) as ctx:
            test_code, model = generate_tests(
                path=payload.path,
                symbol_name=payload.symbol_name,
                instructions=payload.instructions,
                files=source.files,
                parsed=parsed,
            )
            
            generation_time = time.time() - start_time
            
            # Persist test run
            test_run = TestRun(
                user_id=user.id,
                repository_id=source.id,
                repository_name=source.full_name,
                source_type=payload.source_type,
                source_path=payload.path,
                source_symbol=payload.symbol_name,
                instructions=payload.instructions,
                test_code=test_code,
                model_used=model,
                executed=False,
                generation_time_seconds=generation_time,
            )
            
            db.add(test_run)
            db.commit()
            db.refresh(test_run)
            
            # Add metadata
            ctx["metadata"] = {
                "test_run_id": str(test_run.id),
                "test_code_length": len(test_code),
                "model": model,
            }
            
            return TestGenerationResponse(
                test_code=test_code,
                model=model,
                source_path=payload.path,
                source_symbol=payload.symbol_name,
            )
            
    except LLMServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.post("/tests/run", response_model=TestRunResponse)
def run_repository_tests(
    payload: TestRunRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TestRunResponse:
    # Validate syntax
    try:
        ast.parse(payload.test_code)
    except SyntaxError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Test draft has invalid Python syntax at line {exc.lineno or 1}.",
        ) from None
    
    source = _load_source(payload, user, db)
    
    # Create activity logger
    activity_logger = get_activity_logger(db, user)
    
    start_time = time.time()
    
    try:
        with activity_logger.log_action(
            ActionType.TEST_RUN,
            ActionCategory.TESTING,
            f"Running tests on {source.full_name}",
            repository_id=source.id,
            repository_name=source.full_name,
        ) as ctx:
            result = run_generated_tests(source.files, payload.test_code)
            
            execution_time = time.time() - start_time
            
            # Try to find existing test run or create new one
            test_run = TestRun(
                user_id=user.id,
                repository_id=source.id,
                repository_name=source.full_name,
                source_type=payload.source_type,
                source_path="unknown",  # Not provided in run request
                source_symbol="unknown",
                instructions="Manual test execution",
                test_code=payload.test_code,
                model_used="unknown",
                executed=True,
                exit_code=result["exit_code"],
                output=result["output"],
                coverage_percent=result.get("coverage_percent"),
                passed=result["passed"],
                execution_time_seconds=execution_time,
                executed_at=datetime.now(timezone.utc),
            )
            
            db.add(test_run)
            db.commit()
            db.refresh(test_run)
            
            # Add metadata
            ctx["metadata"] = {
                "test_run_id": str(test_run.id),
                "passed": result["passed"],
                "exit_code": result["exit_code"],
                "coverage_percent": result.get("coverage_percent"),
            }
            
            return TestRunResponse.model_validate(result)
            
    except TestSandboxError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.get("/llm/health", response_model=LLMHealthResponse)
def llm_health_check(
    user: User = Depends(get_current_user),
) -> LLMHealthResponse:
    """Check Ollama availability and model status."""
    try:
        provider = get_language_model_provider()
        health = provider.health_check()
        return LLMHealthResponse.model_validate(health)
    except Exception as exc:
        return LLMHealthResponse(
            status="error",
            available=False,
            message=f"Health check failed: {str(exc)[:200]}",
        )


@router.post("/analysis/suggest-fix", response_model=FixSuggestionResponse)
def suggest_finding_fix(
    payload: FixSuggestionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FixSuggestionResponse:
    """Generate AI-powered fix suggestion for a specific analysis finding."""
    source = _load_source(payload, user, db)
    
    # Find the file with the finding
    target_file = next(
        (f for f in source.files if f.path == payload.finding_path),
        None,
    )
    
    if not target_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"File not found: {payload.finding_path}",
        )
    
    # Create activity logger
    activity_logger = get_activity_logger(db, user)
    
    # Extract code context around the finding line
    lines = target_file.content.splitlines()
    finding_line = payload.finding_line - 1  # Convert to 0-indexed
    start_line = max(0, finding_line - 10)
    end_line = min(len(lines), finding_line + 10)
    code_context = "\n".join(lines[start_line:end_line])
    
    finding_dict = {
        "title": payload.finding_title,
        "tool": payload.finding_tool,
        "rule_id": payload.finding_rule_id,
        "severity": payload.finding_severity,
        "path": payload.finding_path,
        "line": payload.finding_line,
        "message": payload.finding_message,
    }
    
    try:
        with activity_logger.log_action(
            ActionType.ANALYSIS_FIX_SUGGEST,
            ActionCategory.ANALYSIS,
            f"AI fix suggestion for {payload.finding_path}:{payload.finding_line}",
            repository_id=source.id,
            repository_name=source.full_name,
        ) as ctx:
            result = suggest_fix(finding_dict, code_context)
            
            # Add metadata
            ctx["metadata"] = {
                "finding_tool": payload.finding_tool,
                "finding_severity": payload.finding_severity,
                "finding_rule_id": payload.finding_rule_id,
                "status": result.get("status"),
            }
            
            return FixSuggestionResponse.model_validate(result)
            
    except LLMServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
