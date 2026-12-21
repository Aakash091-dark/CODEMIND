"""AI-powered intelligence services for code understanding and analysis."""

from app.services.intelligence.code_analyzer import (
    CodeAnalyzerError,
    analyze_with_ai_explanation,
    suggest_fix,
)
from app.services.intelligence.code_assistant import (
    CodeAssistantError,
    answer_with_rag,
    explain_code,
)

__all__ = [
    "CodeAnalyzerError",
    "CodeAssistantError",
    "analyze_with_ai_explanation",
    "answer_with_rag",
    "explain_code",
    "suggest_fix",
]
