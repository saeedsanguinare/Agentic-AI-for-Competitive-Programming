"""
agents/critic_agent.py — Module 5: Validation & Critic Agent.
Runs test cases, edge cases, complexity checks, and code review.
Returns structured feedback for the iterative refinement loop.
"""
import logging
from typing import Optional

from backend.models.validation import ProblemState, ValidationResult, IterationRecord
from backend.services.execution_service import execute_against_tests
from backend.services.llm_service import call_llm_json

logger = logging.getLogger(__name__)

CRITIC_SYSTEM = """You are a senior competitive programmer performing a code review.
Analyze the test failures and the generated C++ code.
Identify the root cause and provide actionable feedback.
Return ONLY valid JSON."""

CRITIC_USER = """Problem:
{problem}

Algorithm Plan:
- Algorithm: {algorithm}
- Transition: {transition}

Generated C++ Code:
```cpp
{code}
```

Compilation result: {compilation_status}
Compilation errors:
{compilation_errors}

Test results:
{test_results}

Failed tests:
{failed_tests}

Analyze the failures and return:
{{
  "failure_diagnosis": "root cause of failures in 1-2 sentences",
  "code_review_issues": ["specific issue 1", "specific issue 2", ...],
  "critic_feedback": [
    "actionable fix 1",
    "actionable fix 2"
  ]
}}"""


def _generate_edge_cases(state: ProblemState) -> list[dict]:
    """Generate structured edge cases based on constraint analysis."""
    analysis = state.constraint_analysis
    if not analysis:
        return []

    edge_cases = []
    n = getattr(analysis, "n_bound", None)

    # Minimum case
    edge_cases.append({
        "label": "Edge: N=1",
        "input": "1\n1\n",
        "expected_output": "",  # Unknown — will be run for crash/timeout detection
        "_is_edge_case": True,
    })

    # Max-ish case — just check it doesn't TLE/crash
    if n and n <= 10**6:
        edge_cases.append({
            "label": f"Edge: N={min(n, 100)}",
            "input": f"{min(n, 100)}\n" + " ".join(["1"] * min(n, 100)) + "\n",
            "expected_output": "",
            "_is_edge_case": True,
        })

    return edge_cases


def run(state: ProblemState) -> ProblemState:
    """Module 5 — Validation & Critic Agent."""
    iteration = state.iteration_number
    state.pipeline_log.append(f"[Critic Agent] Started (iteration {iteration})")

    code = state.generated_code
    if not code or not code.source_code:
        state.pipeline_log.append("[Critic Agent] No code to validate")
        return state

    # Compile and run sample tests
    sample_tests = [
        tc for tc in state.sample_test_cases
        if not tc.get("_is_edge_case", False)
    ]
    edge_tests = _generate_edge_cases(state)

    all_tests = sample_tests + edge_tests
    if not all_tests:
        all_tests = [{"label": "Basic", "input": "", "expected_output": ""}]

    state.pipeline_log.append(
        f"[Critic Agent] Running {len(sample_tests)} sample + {len(edge_tests)} edge tests"
    )

    compilation, test_results = execute_against_tests(
        code.source_code, all_tests, iteration
    )

    state.pipeline_log.append(
        f"[Critic Agent] Compilation: {'OK' if compilation.success else 'FAILED'}"
    )

    if not compilation.success:
        state.pipeline_log.append(f"[Critic Agent] Compile error: {compilation.stderr[:200]}")

    # Filter only sample tests for pass/fail counting (edge cases have unknown expected output)
    sample_results = [r for r in test_results if not r.label.startswith("Edge:") or r.error]
    # For edge case tests: only fail if there's a runtime error
    edge_results = [
        r for r in test_results
        if r.label.startswith("Edge:") and (r.error or "timed out" in r.error.lower())
    ]

    tests_passed = sum(1 for r in sample_results if r.passed)
    tests_failed = sum(1 for r in sample_results if not r.passed)

    # Complexity check
    plan = state.reasoning_plan
    analysis = state.constraint_analysis
    complexity_ok = True
    complexity_notes = ""
    if plan and analysis:
        req = getattr(analysis, "required_complexity", "")
        proposed = plan.time_complexity
        # Simple heuristic: if required is O(N log N) and proposed is O(N²), flag it
        if "N²" in proposed or "N^2" in proposed or "N*N" in proposed:
            if req and ("N log N" in req or "O(N)" in req):
                complexity_ok = False
                complexity_notes = f"Proposed {proposed} may exceed required {req}"

    # Determine overall status
    if not compilation.success:
        overall_status = "FAIL"
    elif tests_failed > 0:
        overall_status = "FAIL"
    elif edge_results:
        overall_status = "FAIL"
    else:
        overall_status = "PASS"

    state.pipeline_log.append(
        f"[Critic Agent] Tests: {tests_passed} passed, {tests_failed} failed. Status: {overall_status}"
    )

    # If failing, ask LLM for diagnosis
    code_review_issues = []
    critic_feedback = []

    if overall_status == "FAIL":
        failed_test_text = "\n".join(
            f"- {r.label}: expected='{r.expected_output[:50]}' got='{r.actual_output[:50]}' err='{r.error[:100]}'"
            for r in test_results
            if not r.passed
        )

        try:
            critic_result = call_llm_json(
                CRITIC_SYSTEM,
                CRITIC_USER.format(
                    problem=state.problem_statement[:1500],
                    algorithm=getattr(plan, "algorithm", "") if plan else "",
                    transition=getattr(plan, "transition", "") if plan else "",
                    code=code.source_code[:2000],
                    compilation_status="SUCCESS" if compilation.success else "FAILED",
                    compilation_errors=compilation.stderr[:500] if not compilation.success else "None",
                    test_results="\n".join(
                        f"- {r.label}: {'PASS' if r.passed else 'FAIL'}"
                        for r in test_results[:10]
                    ),
                    failed_tests=failed_test_text or "No sample test failures (edge case issues)",
                ),
            )
            code_review_issues = critic_result.get("code_review_issues", [])
            critic_feedback = critic_result.get("critic_feedback", [])
            state.pipeline_log.append(
                f"[Critic Agent] Feedback: {critic_feedback[:2]}"
            )
        except Exception as e:
            logger.warning(f"Critic LLM call failed: {e}")
            critic_feedback = ["Review the failed test cases and fix the implementation."]

    if not complexity_ok:
        critic_feedback.append(f"Complexity issue: {complexity_notes}")

    from backend.models.validation import ValidationResult
    validation = ValidationResult(
        status=overall_status,
        compilation=compilation,
        tests_passed=tests_passed,
        tests_failed=tests_failed,
        test_results=test_results,
        complexity_check_passed=complexity_ok,
        complexity_check_notes=complexity_notes,
        code_review_issues=code_review_issues,
        critic_feedback=critic_feedback,
        iteration=iteration,
    )

    state.validation_result = validation

    # Record this iteration
    plan_summary = getattr(plan, "algorithm", "Unknown") if plan else "Unknown"
    code_preview = (code.source_code[:80] + "...") if code.source_code else ""
    state.iteration_history.append(
        IterationRecord(
            iteration=iteration,
            status=overall_status,
            reasoning_summary=f"{plan_summary}: {getattr(plan, 'key_observation', '')[:100] if plan else ''}",
            code_snippet_preview=code_preview,
            validation_status=overall_status,
            failure_reasons=[r.error[:100] for r in test_results if not r.passed][:3],
            critic_feedback=critic_feedback,
        )
    )

    return state
