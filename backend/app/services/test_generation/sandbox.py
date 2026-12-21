import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.core.config import Settings, get_settings
from app.services.analysis.static_analysis import write_repository_tree
from app.services.ingestion.repository_import import RepositoryFileContent

TEST_TIMEOUT_SECONDS = 120
MAX_TEST_OUTPUT_CHARACTERS = 20_000
COVERAGE_MARKER = "__CODEMIND_COVERAGE_JSON__"
DEFAULT_RUNNER_IMAGE = "codemind-test-runner:latest"


class TestSandboxError(Exception):
    pass


def run_generated_tests(
    files: list[RepositoryFileContent],
    test_code: str,
    settings: Settings | None = None,
) -> dict[str, Any]:
    configured = settings or get_settings()
    docker = shutil.which("docker")
    if docker is None:
        raise TestSandboxError(
            "Docker is required to run generated tests. Install Docker Desktop and try again."
        )
    _ensure_runner_image(docker, configured.test_runner_image)

    with tempfile.TemporaryDirectory(prefix="codemind-test-") as root:
        write_repository_tree(files, root)
        test_name = f"test_codemind_generated_{uuid4().hex}.py"
        test_path = Path(root, "tests", test_name)
        test_path.parent.mkdir(parents=True, exist_ok=True)
        test_path.write_text(test_code, encoding="utf-8")
        command = [
            docker,
            "run",
            "--rm",
            "--network",
            "none",
            "--cpus=1",
            "--memory=512m",
            "--pids-limit=64",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--user=10001:10001",
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=64m,uid=10001,gid=10001",
            "--mount",
            f"type=bind,source={root},target=/source,readonly",
            configured.test_runner_image,
            "sh",
            "-c",
            (
                "mkdir -p /tmp/project && cp -R /source/. /tmp/project/ && "
                "cd /tmp/project && "
                f"coverage run --data-file=/tmp/.coverage -m pytest -q tests/{test_name}; "
                "test_status=$?; "
                "coverage json --data-file=/tmp/.coverage -o /tmp/coverage.json "
                ">/dev/null 2>&1 || true; "
                f"printf '\\n{COVERAGE_MARKER}\\n'; "
                "cat /tmp/coverage.json 2>/dev/null || true; "
                "exit $test_status"
            ),
        ]
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=TEST_TIMEOUT_SECONDS,
                check=False,
            )
        except subprocess.TimeoutExpired:
            raise TestSandboxError(
                f"Test execution exceeded the {TEST_TIMEOUT_SECONDS}-second limit."
            ) from None
        except OSError:
            raise TestSandboxError("Docker could not be started.") from None

    if result.returncode in {125, 126, 127}:
        detail = (result.stderr or result.stdout).strip()
        raise TestSandboxError(
            detail[:1000]
            or "Docker could not start the test runner. Build the CODEMIND test-runner image and retry."
        )

    output = "\n".join(
        part.strip()
        for part in (result.stdout, result.stderr)
        if part and part.strip()
    )
    coverage_percent, user_output = _extract_coverage(output)
    return {
        "exit_code": result.returncode,
        "output": user_output[-MAX_TEST_OUTPUT_CHARACTERS:],
        "coverage_percent": coverage_percent,
        "passed": result.returncode == 0,
    }


def _ensure_runner_image(docker: str, image: str) -> None:
    inspection = subprocess.run(
        [docker, "image", "inspect", image],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if inspection.returncode == 0:
        return
    if image != DEFAULT_RUNNER_IMAGE:
        raise TestSandboxError(
            f"Test runner image '{image}' is unavailable. Build it or configure CODEMIND_TEST_RUNNER_IMAGE."
        )

    backend_root = Path(__file__).resolve().parents[3]
    dockerfile = backend_root / "Dockerfile.test-runner"
    try:
        build = subprocess.run(
            [
                docker,
                "build",
                "--tag",
                image,
                "--file",
                str(dockerfile),
                str(backend_root),
            ],
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise TestSandboxError(
            "Building the isolated test runner exceeded the 10-minute limit."
        ) from None
    except OSError:
        raise TestSandboxError("Docker could not build the test runner image.") from None
    if build.returncode != 0:
        detail = (build.stderr or build.stdout).strip()
        raise TestSandboxError(
            detail[-2000:] or "Docker failed to build the isolated test runner image."
        )


def _extract_coverage(output: str) -> tuple[float | None, str]:
    before, marker, after = output.partition(COVERAGE_MARKER)
    if not marker:
        return None, output
    try:
        coverage_payload = json.loads(after.strip())
    except json.JSONDecodeError:
        return None, before.strip()
    totals = coverage_payload.get("totals", {}) if isinstance(coverage_payload, dict) else {}
    percent = totals.get("percent_covered") if isinstance(totals, dict) else None
    if not isinstance(percent, (float, int)):
        return None, before.strip()
    return float(percent), before.strip()
