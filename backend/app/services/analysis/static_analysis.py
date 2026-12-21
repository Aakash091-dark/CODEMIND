import json
import subprocess
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any

from app.services.ingestion.repository_import import RepositoryFileContent

ANALYZER_TIMEOUT_SECONDS = 45
ANALYZER_RULES = PurePosixPath(__file__).with_name("rules.yml")


def write_repository_tree(
    files: list[RepositoryFileContent],
    root: str,
) -> None:
    for file in files:
        path = PurePosixPath(file.path)
        if (
            path.is_absolute()
            or not path.parts
            or any(part in {"", ".", ".."} for part in path.parts)
        ):
            raise ValueError("Repository contains an unsafe source path.")
        target = Path(root).joinpath(*path.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(file.content, encoding="utf-8")


def _run_analyzer(
    name: str,
    command: list[str],
    cwd: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=ANALYZER_TIMEOUT_SECONDS,
            check=False,
        )
    except FileNotFoundError:
        return (
            {
                "name": name,
                "status": "unavailable",
                "message": f"{name} is not installed on the backend.",
            },
            [],
        )
    except subprocess.TimeoutExpired:
        return (
            {
                "name": name,
                "status": "timed_out",
                "message": f"{name} exceeded the {ANALYZER_TIMEOUT_SECONDS}-second limit.",
            },
            [],
        )

    payload = {}
    if result.stdout.strip():
        try:
            payload = json.loads(result.stdout)
        except json.JSONDecodeError:
            pass

    if result.returncode not in {0, 1}:
        message = result.stderr.strip()[:1000]
        if not message and payload and isinstance(payload, dict):
            errors = payload.get("errors", [])
            if errors and isinstance(errors, list) and isinstance(errors[0], dict):
                message = errors[0].get("message", "") or errors[0].get("long_msg", "")
        return (
            {
                "name": name,
                "status": "failed",
                "message": message or f"Exited with code {result.returncode}.",
            },
            [],
        )

    if not payload and result.stdout.strip():
        return (
            {
                "name": name,
                "status": "failed",
                "message": f"{name} returned invalid JSON.",
            },
            [],
        )

    findings = _normalize_findings(name, payload, cwd)
    return (
        {
            "name": name,
            "status": "completed",
            "finding_count": len(findings),
        },
        findings,
    )


def _make_relative(path_str: str, root_str: str) -> str:
    if not path_str:
        return ""
    try:
        path = Path(path_str)
        if path.is_absolute():
            return str(path.relative_to(Path(root_str)).as_posix())
        return str(path.as_posix())
    except ValueError:
        return path_str.replace("\\", "/")


def _normalize_findings(
    tool: str,
    payload: dict[str, Any],
    root: str,
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if tool == "ruff":
        results = payload if isinstance(payload, list) else []
        for item in results:
            if not isinstance(item, dict):
                continue
            location = item.get("location") or {}
            findings.append(
                {
                    "tool": tool,
                    "rule_id": item.get("code", "unknown"),
                    "severity": "warning",
                    "title": item.get("message", "Ruff finding"),
                    "path": _make_relative(item.get("filename", ""), root),
                    "line": (location.get("row") or 1) if isinstance(location, dict) else 1,
                    "message": item.get("message", ""),
                }
            )
    elif tool == "bandit":
        results = payload.get("results", []) if isinstance(payload, dict) else []
        for item in results:
            if not isinstance(item, dict):
                continue
            findings.append(
                {
                    "tool": tool,
                    "rule_id": item.get("test_id", "unknown"),
                    "severity": str(item.get("issue_severity", "LOW")).lower(),
                    "title": item.get("issue_text", "Bandit finding"),
                    "path": _make_relative(item.get("filename", ""), root),
                    "line": item.get("line_number", 1),
                    "message": item.get("issue_text", ""),
                    "confidence": item.get("issue_confidence"),
                }
            )
    else:
        results = payload.get("results", []) if isinstance(payload, dict) else []
        for item in results:
            if not isinstance(item, dict):
                continue
            extra = item.get("extra") or {}
            start = item.get("start") or {}
            findings.append(
                {
                    "tool": tool,
                    "rule_id": item.get("check_id", "unknown"),
                    "severity": str(extra.get("severity", "INFO")).lower(),
                    "title": extra.get("message", "Semgrep finding"),
                    "path": _make_relative(item.get("path", ""), root),
                    "line": start.get("line", 1),
                    "message": extra.get("message", ""),
                }
            )
    return findings


def analyze_python_files(
    files: list[RepositoryFileContent],
) -> dict[str, Any]:
    python_files = [file for file in files if file.path.endswith(".py")]
    if not python_files:
        return {
            "scope": "python",
            "files_scanned": 0,
            "findings": [],
            "tools": [],
            "message": "No Python source files were found in this repository.",
        }

    with tempfile.TemporaryDirectory(prefix="codemind-analysis-") as root:
        write_repository_tree(python_files, root)
        results: list[dict[str, Any]] = []
        findings: list[dict[str, Any]] = []
        commands = [
            ("semgrep", ["semgrep", "scan", "--config", str(ANALYZER_RULES), "--json", "--metrics=off", "--disable-version-check", "."]),
            ("ruff", ["ruff", "check", "--output-format=json", "."]),
            ("bandit", ["bandit", "-q", "-r", ".", "-f", "json"]),
        ]
        for name, command in commands:
            tool_result, tool_findings = _run_analyzer(name, command, root)
            results.append(tool_result)
            findings.extend(tool_findings)

    return {
        "scope": "python",
        "files_scanned": len(python_files),
        "findings": findings,
        "tools": results,
    }
