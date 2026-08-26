"""
models/validation.py — Output of the Validation & Critic Agent.
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal


class TestResult(BaseModel):
    label: str
    input: str
    expected_output: str
    actual_output: str
    passed: bool
    execution_time_ms: float = 0.0
    error: str = ""


class CompilationResult(BaseModel):
    success: bool
    stdout: str = ""
    stderr: str = ""
    return_code: int = 0


class ValidationResult(BaseModel):
    """Complete output of Module 5 — Validation & Critic Agent."""
    status: Literal["PASS", "FAIL", "ERROR", "TIMEOUT"] = "FAIL"
    compilation: Optional[CompilationResult] = None
    tests_passed: int = 0
    tests_failed: int = 0
    test_results: list[TestResult] = Field(default_factory=list)
    complexity_check_passed: bool = True
    complexity_check_notes: str = ""
    code_review_issues: list[str] = Field(default_factory=list)
    critic_feedback: list[str] = Field(default_factory=list)
    iteration: int = 1


class IterationRecord(BaseModel):
    """Records the outcome of a single iteration."""
    iteration: int
    status: str
    reasoning_summary: str = ""
    code_snippet_preview: str = ""
    validation_status: str = ""
    failure_reasons: list[str] = Field(default_factory=list)
    critic_feedback: list[str] = Field(default_factory=list)


class ProblemState(BaseModel):
    """
    Central shared state object that flows through the entire pipeline.
    Every agent reads from and writes to this object.
    """
    # ── Input ─────────────────────────────────────────────────────────────
    session_id: str = ""
    problem_statement: str = ""

    # ── Module 1 output ───────────────────────────────────────────────────
    constraint_analysis: Optional[object] = None   # ConstraintAnalysis

    # ── Module 2 output ───────────────────────────────────────────────────
    strategy_retrieval: Optional[object] = None    # StrategyRetrieval

    # ── Module 3 output ───────────────────────────────────────────────────
    reasoning_plan: Optional[object] = None        # ReasoningPlan

    # ── Module 4 output ───────────────────────────────────────────────────
    generated_code: Optional[object] = None        # GeneratedCode

    # ── Module 5 output ───────────────────────────────────────────────────
    validation_result: Optional[object] = None     # ValidationResult

    # ── Iteration tracking ─────────────────────────────────────────────────
    iteration_number: int = 0
    iteration_history: list[IterationRecord] = Field(default_factory=list)
    max_iterations: int = 3

    # ── Pipeline status ───────────────────────────────────────────────────
    final_status: Literal["pending", "running", "pass", "fail", "error"] = "pending"
    pipeline_log: list[str] = Field(default_factory=list)

    # ── Sample test cases extracted from problem ──────────────────────────
    sample_test_cases: list[dict] = Field(default_factory=list)

    class Config:
        arbitrary_types_allowed = True
