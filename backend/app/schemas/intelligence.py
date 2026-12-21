from typing import Annotated, Literal

from pydantic import BaseModel, StringConstraints

RepositorySourceType = Literal["github", "public_url", "zip"]
RepositoryId = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]
PromptText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=8000)]


class RepositorySelection(BaseModel):
    repository_id: RepositoryId
    source_type: RepositorySourceType


class RepositorySymbolsRequest(RepositorySelection):
    pass


class RepositorySymbolResponse(BaseModel):
    name: str
    kind: Literal["class", "function"]
    path: str
    start_line: int
    end_line: int


class RepositorySymbolsResponse(BaseModel):
    repository_id: str
    full_name: str
    symbols: list[RepositorySymbolResponse]
    syntax_errors: list[dict[str, int | str]]
    python_files: int


class AnalysisRequest(RepositorySelection):
    use_ai: bool = False  # Whether to include AI explanations


class AnalysisFinding(BaseModel):
    tool: str
    rule_id: str
    severity: str
    title: str
    path: str
    line: int
    message: str
    confidence: str | None = None


class AnalysisToolStatus(BaseModel):
    name: str
    status: Literal["completed", "unavailable", "timed_out", "failed"]
    finding_count: int | None = None
    message: str | None = None


class AIAssessment(BaseModel):
    summary: str | None = None
    model: str | None = None
    findings_analyzed: int = 0
    error: str | None = None


class AnalysisResponse(BaseModel):
    repository_id: str
    full_name: str
    scope: str
    files_scanned: int
    findings: list[AnalysisFinding]
    tools: list[AnalysisToolStatus]
    message: str | None = None
    ai_assessment: AIAssessment | None = None


class AssistantChatRequest(RepositorySelection):
    question: PromptText
    reasoning: bool = False


class RepositoryCitation(BaseModel):
    path: str
    start_line: int
    end_line: int
    similarity: float | None = None


class AssistantChatResponse(BaseModel):
    answer: str
    model: str
    citations: list[RepositoryCitation]


class TestGenerationRequest(RepositorySelection):
    path: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1024)]
    symbol_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
    instructions: PromptText


class TestGenerationResponse(BaseModel):
    test_code: str
    model: str
    source_path: str
    source_symbol: str


class TestRunRequest(RepositorySelection):
    test_code: Annotated[str, StringConstraints(min_length=1, max_length=65536)]


class TestRunResponse(BaseModel):
    exit_code: int
    output: str
    coverage_percent: float | None
    passed: bool


class LLMHealthResponse(BaseModel):
    status: str
    available: bool
    base_url: str | None = None
    code_model: str | None = None
    code_model_available: bool | None = None
    reasoning_model: str | None = None
    reasoning_model_available: bool | None = None
    available_models: list[str] | None = None
    message: str | None = None


class FixSuggestionRequest(RepositorySelection):
    finding_path: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1024)]
    finding_line: int
    finding_tool: str
    finding_rule_id: str
    finding_severity: str
    finding_title: str
    finding_message: str


class FixSuggestionResponse(BaseModel):
    explanation: str | None = None
    model: str | None = None
    status: str
    error: str | None = None



# Historical data schemas

class AnalysisRunSummary(BaseModel):
    id: str
    repository_id: str
    repository_name: str
    total_findings: int
    files_scanned: int
    has_ai_assessment: bool
    created_at: str


class AnalysisRunDetail(BaseModel):
    id: str
    repository_id: str
    repository_name: str
    source_type: str
    scope: str
    files_scanned: int
    total_findings: int
    findings: list[AnalysisFinding]
    tools: list[AnalysisToolStatus]
    ai_assessment: AIAssessment | None
    duration_seconds: float | None
    created_at: str


class TestRunSummary(BaseModel):
    id: str
    repository_id: str
    repository_name: str
    source_path: str
    source_symbol: str
    executed: bool
    passed: bool | None
    coverage_percent: float | None
    created_at: str


class TestRunDetail(BaseModel):
    id: str
    repository_id: str
    repository_name: str
    source_type: str
    source_path: str
    source_symbol: str
    instructions: str
    test_code: str
    model_used: str
    executed: bool
    exit_code: int | None
    output: str | None
    coverage_percent: float | None
    passed: bool | None
    generation_time_seconds: float | None
    execution_time_seconds: float | None
    created_at: str
    executed_at: str | None


class ActivityLogEntry(BaseModel):
    id: str
    action_type: str
    action_category: str
    description: str
    repository_id: str | None
    repository_name: str | None
    endpoint: str | None
    method: str | None
    status: str
    error_message: str | None
    metadata: dict[str, Any] | None
    duration_ms: int | None
    created_at: str


class ActivityLogListResponse(BaseModel):
    logs: list[ActivityLogEntry]
    total: int
    page: int
    page_size: int
    has_more: bool


class AnalysisHistoryResponse(BaseModel):
    analyses: list[AnalysisRunSummary]
    total: int
    has_more: bool


class TestHistoryResponse(BaseModel):
    tests: list[TestRunSummary]
    total: int
    has_more: bool
