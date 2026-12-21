"""AI-enhanced code analysis with explanation and fix suggestions."""

import logging
from typing import Any

from app.core.config import Settings, get_settings
from app.services.analysis.static_analysis import analyze_python_files
from app.services.ingestion.repository_import import RepositoryFileContent
from app.services.llm import LLMServiceError, code_model, get_language_model_provider

logger = logging.getLogger(__name__)

MAX_FINDINGS_FOR_AI = 20
MAX_CODE_CONTEXT = 2000


class CodeAnalyzerError(Exception):
    """Raised when code analysis operations fail."""


def analyze_with_ai_explanation(
    files: list[RepositoryFileContent],
    *,
    explain_findings: bool = True,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """
    Analyze code with static analysis tools and provide AI explanations.
    
    Args:
        files: Repository files to analyze
        explain_findings: Whether to generate AI explanations for findings
        settings: Optional settings override
        
    Returns:
        Analysis results with AI-enhanced explanations
    """
    # Run static analysis
    analysis_result = analyze_python_files(files)
    
    if not explain_findings or not analysis_result.get("findings"):
        return analysis_result
    
    # Enhance top findings with AI explanations
    configured = settings or get_settings()
    findings = analysis_result["findings"][:MAX_FINDINGS_FOR_AI]
    
    # Group findings by severity for prioritization
    high_severity = [f for f in findings if f["severity"] in {"high", "error"}]
    medium_severity = [f for f in findings if f["severity"] in {"medium", "warning"}]
    
    findings_to_explain = (high_severity[:10] + medium_severity[:10])[:15]
    
    if not findings_to_explain:
        return analysis_result
    
    # Generate AI explanations for selected findings
    provider = get_language_model_provider(configured)
    model = code_model(configured)
    
    # Build a summary of findings for AI context
    findings_summary = "\n".join([
        f"- {f['path']}:{f['line']} [{f['tool']}:{f['rule_id']}] "
        f"{f['severity'].upper()}: {f['title']}"
        for f in findings_to_explain
    ])
    
    try:
        overall_assessment = provider.chat(
            [
                {
                    "role": "system",
                    "content": (
                        "You are CODEMIND, a code security and quality expert. "
                        "Analyze the static analysis findings and provide a brief assessment. "
                        "Prioritize by severity and impact. Be concise and actionable."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Static analysis found {len(analysis_result['findings'])} issues:\n\n"
                        f"{findings_summary}\n\n"
                        "Provide a brief summary of the most critical issues and overall code health."
                    ),
                },
            ],
            model=model,
        )
        
        analysis_result["ai_assessment"] = {
            "summary": overall_assessment,
            "model": model,
            "findings_analyzed": len(findings_to_explain),
        }
    except LLMServiceError as exc:
        logger.warning(f"Failed to generate AI assessment: {exc}")
        analysis_result["ai_assessment"] = {
            "error": str(exc),
            "findings_analyzed": 0,
        }
    
    return analysis_result


def suggest_fix(
    finding: dict[str, Any],
    code_context: str,
    *,
    settings: Settings | None = None,
) -> dict[str, str]:
    """
    Generate AI-powered fix suggestion for a specific finding.
    
    Args:
        finding: Analysis finding with tool, rule_id, path, line, message
        code_context: Surrounding code context
        settings: Optional settings override
        
    Returns:
        Dict with explanation and suggested fix
    """
    configured = settings or get_settings()
    
    if len(code_context) > MAX_CODE_CONTEXT:
        # Truncate context if too large
        lines = code_context.splitlines()
        # Keep lines around the issue
        issue_line = finding.get("line", 1)
        start_idx = max(0, issue_line - 20)
        end_idx = min(len(lines), issue_line + 20)
        code_context = "\n".join(lines[start_idx:end_idx])
    
    provider = get_language_model_provider(configured)
    model = code_model(configured)
    
    try:
        fix_suggestion = provider.chat(
            [
                {
                    "role": "system",
                    "content": (
                        "You are CODEMIND, a code security and quality expert. "
                        "Explain the security or quality issue clearly and suggest a fix. "
                        "Provide both explanation and corrected code. Be specific and practical."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Issue: {finding['title']}\n"
                        f"Tool: {finding['tool']} ({finding['rule_id']})\n"
                        f"Severity: {finding['severity']}\n"
                        f"File: {finding['path']}:{finding['line']}\n"
                        f"Message: {finding.get('message', 'No details')}\n\n"
                        f"Code context:\n```python\n{code_context}\n```\n\n"
                        "Explain why this is an issue and how to fix it."
                    ),
                },
            ],
            model=model,
        )
        
        return {
            "explanation": fix_suggestion,
            "model": model,
            "status": "success",
        }
    except LLMServiceError as exc:
        logger.error(f"Failed to generate fix suggestion: {exc}")
        return {
            "error": str(exc),
            "status": "failed",
        }
