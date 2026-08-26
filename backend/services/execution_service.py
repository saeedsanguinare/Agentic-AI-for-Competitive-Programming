"""
services/execution_service.py — C++ compilation and execution sandbox.
Runs generated code against test inputs with strict timeout enforcement.
Never crashes the FastAPI server on execution failure.
"""
import logging
import os
import subprocess
import tempfile
import time
from pathlib import Path

from backend.config import settings
from backend.models.validation import CompilationResult, TestResult

logger = logging.getLogger(__name__)


def compile_cpp(source_code: str) -> CompilationResult:
    """
    Write source_code to a temp .cpp file and compile it with g++.
    Returns a CompilationResult with success flag and any error output.
    """
    settings.SANDBOX_TEMP_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(
        suffix=".cpp",
        dir=settings.SANDBOX_TEMP_DIR,
        delete=False,
        mode="w",
        encoding="utf-8",
    ) as src_file:
        src_file.write(source_code)
        src_path = Path(src_file.name)

    bin_path = src_path.with_suffix("")  # drop .cpp

    cmd = [
        settings.GPP_PATH,
        str(src_path),
        "-o", str(bin_path),
        "-std=c++17",
        "-O2",
        "-Wall",
        "-Wextra",
        "-o", str(bin_path),
    ]

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
        )
        result = CompilationResult(
            success=proc.returncode == 0,
            stdout=proc.stdout,
            stderr=proc.stderr,
            return_code=proc.returncode,
        )
    except subprocess.TimeoutExpired:
        result = CompilationResult(
            success=False,
            stderr="Compilation timed out after 30 seconds.",
            return_code=-1,
        )
    except FileNotFoundError:
        result = CompilationResult(
            success=False,
            stderr=f"g++ not found at '{settings.GPP_PATH}'. Install g++ and set GPP_PATH in .env.",
            return_code=-1,
        )
    except Exception as e:
        result = CompilationResult(
            success=False,
            stderr=f"Unexpected compilation error: {e}",
            return_code=-1,
        )
    finally:
        # Clean up source file regardless
        try:
            src_path.unlink(missing_ok=True)
        except Exception:
            pass

    if not result.success:
        try:
            bin_path.unlink(missing_ok=True)
        except Exception:
            pass

    # Store binary path on result for later execution
    result._bin_path = str(bin_path) if result.success else None  # type: ignore[attr-defined]
    return result


def run_binary(
    bin_path: str,
    stdin_data: str,
    timeout: int = None,
) -> tuple[str, str, int, float]:
    """
    Run a compiled binary with the given stdin.
    Returns (stdout, stderr, exit_code, elapsed_ms).
    """
    if timeout is None:
        timeout = settings.EXECUTION_TIMEOUT

    start = time.monotonic()
    try:
        proc = subprocess.run(
            [bin_path],
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        elapsed_ms = (time.monotonic() - start) * 1000
        return proc.stdout, proc.stderr, proc.returncode, elapsed_ms
    except subprocess.TimeoutExpired:
        elapsed_ms = (time.monotonic() - start) * 1000
        return "", f"Execution timed out after {timeout}s", -9, elapsed_ms
    except Exception as e:
        elapsed_ms = (time.monotonic() - start) * 1000
        return "", f"Execution error: {e}", -1, elapsed_ms


def execute_against_tests(
    source_code: str,
    test_cases: list[dict],
    iteration: int = 1,
) -> tuple[CompilationResult, list[TestResult]]:
    """
    Full pipeline: compile then run against all test cases.
    Returns (compilation_result, list[TestResult]).
    """
    compilation = compile_cpp(source_code)

    if not compilation.success:
        return compilation, []

    bin_path = getattr(compilation, "_bin_path", None)
    if not bin_path:
        compilation.success = False
        compilation.stderr = "Binary path not set after compilation."
        return compilation, []

    test_results: list[TestResult] = []
    for i, tc in enumerate(test_cases):
        label = tc.get("label", f"Test {i+1}")
        inp = tc.get("input", "")
        expected = tc.get("expected_output", "").strip()

        stdout, stderr, exit_code, elapsed = run_binary(bin_path, inp)
        actual = stdout.strip()

        if expected == "":
            # No expected output defined — only verify the program exits cleanly (no crash/TLE)
            passed = exit_code == 0
        else:
            passed = (actual == expected) and exit_code == 0

        test_results.append(
            TestResult(
                label=label,
                input=inp,
                expected_output=expected,
                actual_output=actual,
                passed=passed,
                execution_time_ms=round(elapsed, 2),
                error=stderr if not passed else "",
            )
        )


    # Cleanup binary
    try:
        Path(bin_path).unlink(missing_ok=True)
    except Exception:
        pass

    return compilation, test_results
