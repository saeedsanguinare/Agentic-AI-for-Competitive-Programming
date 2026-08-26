"""
services/pipeline_service.py — Central orchestrator for the 5-module pipeline.
Manages the iterative feedback loop and emits SSE events.
"""
import asyncio
import json
import logging
import time
import uuid
from typing import AsyncIterator, Optional

from backend.agents import (
    constraint_agent,
    retrieval_agent,
    reasoning_agent,
    implementation_agent,
    critic_agent,
)
from backend.config import settings
from backend.models.validation import ProblemState

logger = logging.getLogger(__name__)


def _emit(event: str, data: dict = None) -> str:
    """Format a Server-Sent Event string."""
    payload = {"event": event}
    if data:
        payload["data"] = data
    return f"data: {json.dumps(payload)}\n\n"


def _state_snapshot(state: ProblemState) -> dict:
    """Return a JSON-serializable snapshot of the current state."""
    snap: dict = {
        "session_id": state.session_id,
        "iteration_number": state.iteration_number,
        "final_status": state.final_status,
        "pipeline_log": state.pipeline_log[-20:],  # last 20 entries
    }

    if state.constraint_analysis:
        a = state.constraint_analysis
        snap["constraint_analysis"] = {
            "problem_type": getattr(a, "problem_type", ""),
            "n_bound": getattr(a, "n_bound", None),
            "m_bound": getattr(a, "m_bound", None),
            "required_complexity": getattr(a, "required_complexity", ""),
            "feasible_complexities": [
                {"notation": c.notation, "feasible": c.feasible, "reason": c.reason}
                for c in getattr(a, "feasible_complexities", [])
            ],
            "identified_topics": getattr(a, "identified_topics", []),
            "edge_cases": getattr(a, "edge_cases", []),
            "variables": getattr(a, "variables", {}),
            "raw_summary": getattr(a, "raw_summary", ""),
            "time_limit_seconds": getattr(a, "time_limit_seconds", None),
            "memory_limit_mb": getattr(a, "memory_limit_mb", None),
            "algorithmic_restrictions": getattr(a, "algorithmic_restrictions", []),
        }

    if state.strategy_retrieval:
        sr = state.strategy_retrieval
        snap["strategy_retrieval"] = {
            "selected_strategy": sr.selected_strategy,
            "selection_rationale": sr.selection_rationale,
            "retrieved": [
                {
                    "name": s.name,
                    "description": s.description,
                    "when_to_use": s.when_to_use,
                    "complexity": s.complexity,
                    "similarity_score": s.similarity_score,
                    "typical_signals": s.typical_signals,
                }
                for s in sr.retrieved[:5]
            ],
        }

    if state.reasoning_plan:
        p = state.reasoning_plan
        snap["reasoning_plan"] = {
            "interpretation": p.interpretation,
            "key_observation": p.key_observation,
            "algorithm": p.algorithm,
            "why_algorithm_fits": p.why_algorithm_fits,
            "state_definition": p.state_definition,
            "transition": p.transition,
            "data_structures": p.data_structures,
            "pseudocode": p.pseudocode,
            "time_complexity": p.time_complexity,
            "space_complexity": p.space_complexity,
            "edge_cases": p.edge_cases,
            "potential_pitfalls": p.potential_pitfalls,
        }

    if state.generated_code:
        gc = state.generated_code
        snap["generated_code"] = {
            "source_code": gc.source_code,
            "language": gc.language,
            "implementation_notes": gc.implementation_notes,
            "iteration": gc.iteration,
        }

    if state.validation_result:
        vr = state.validation_result
        compilation = vr.compilation
        snap["validation_result"] = {
            "status": vr.status,
            "tests_passed": vr.tests_passed,
            "tests_failed": vr.tests_failed,
            "complexity_check_passed": vr.complexity_check_passed,
            "complexity_check_notes": vr.complexity_check_notes,
            "code_review_issues": vr.code_review_issues,
            "critic_feedback": vr.critic_feedback,
            "compilation": {
                "success": compilation.success if compilation else False,
                "stderr": (compilation.stderr or "")[:500] if compilation else "",
            } if compilation else None,
            "test_results": [
                {
                    "label": r.label,
                    "input": r.input[:200],
                    "expected_output": r.expected_output[:200],
                    "actual_output": r.actual_output[:200],
                    "passed": r.passed,
                    "execution_time_ms": r.execution_time_ms,
                    "error": r.error[:200],
                }
                for r in vr.test_results[:20]
            ],
            "iteration": vr.iteration,
        }

    snap["iteration_history"] = [
        {
            "iteration": ih.iteration,
            "status": ih.status,
            "reasoning_summary": ih.reasoning_summary,
            "validation_status": ih.validation_status,
            "failure_reasons": ih.failure_reasons,
            "critic_feedback": ih.critic_feedback,
        }
        for ih in state.iteration_history
    ]

    return snap


async def run_pipeline(problem_statement: str, session_id: str = None) -> AsyncIterator[str]:
    """
    Main pipeline orchestrator. Yields SSE events for each stage.
    Implements the iterative feedback loop up to MAX_ITERATIONS.
    """
    if not session_id:
        session_id = str(uuid.uuid4())

    start_time = time.monotonic()

    # Initialize shared state
    state = ProblemState(
        session_id=session_id,
        problem_statement=problem_statement,
        max_iterations=settings.MAX_ITERATIONS,
        final_status="running",
    )

    yield _emit("pipeline_started", {"session_id": session_id})

    # ── Module 1: Constraint Analyzer ─────────────────────────────────────
    yield _emit("constraint_analysis_started")
    try:
        loop = asyncio.get_event_loop()
        state = await loop.run_in_executor(None, constraint_agent.run, state)
        yield _emit("constraint_analysis_completed", _state_snapshot(state))
    except Exception as e:
        logger.error(f"Constraint agent failed: {e}")
        yield _emit("error", {"stage": "constraint_analysis", "message": str(e)})

    # ── Module 2: Retrieval ────────────────────────────────────────────────
    yield _emit("retrieval_started")
    try:
        state = await loop.run_in_executor(None, retrieval_agent.run, state)
        yield _emit("retrieval_completed", _state_snapshot(state))
    except Exception as e:
        logger.error(f"Retrieval agent failed: {e}")
        yield _emit("error", {"stage": "retrieval", "message": str(e)})

    # ── Iterative loop: Reasoning → Code → Validation ──────────────────────
    critic_feedback: list[str] = []
    passed = False

    for iteration in range(1, settings.MAX_ITERATIONS + 1):
        state.iteration_number = iteration

        # Module 3: Reasoning
        yield _emit("reasoning_started", {"iteration": iteration})
        try:
            state = await loop.run_in_executor(
                None, lambda s=state, fb=critic_feedback: reasoning_agent.run(s, fb)
            )
            yield _emit("reasoning_completed", _state_snapshot(state))
        except Exception as e:
            logger.error(f"Reasoning agent failed (iter {iteration}): {e}")
            yield _emit("error", {"stage": "reasoning", "iteration": iteration, "message": str(e)})
            break

        # Module 4: Code Generation
        yield _emit("code_generation_started", {"iteration": iteration})
        try:
            state = await loop.run_in_executor(
                None, lambda s=state, fb=critic_feedback: implementation_agent.run(s, fb)
            )
            yield _emit("code_generation_completed", _state_snapshot(state))
        except Exception as e:
            logger.error(f"Implementation agent failed (iter {iteration}): {e}")
            yield _emit("error", {"stage": "code_generation", "iteration": iteration, "message": str(e)})
            break

        # Module 5: Validation + Critic
        yield _emit("validation_started", {"iteration": iteration})
        try:
            state = await loop.run_in_executor(None, critic_agent.run, state)
            yield _emit("validation_completed", _state_snapshot(state))
        except Exception as e:
            logger.error(f"Critic agent failed (iter {iteration}): {e}")
            yield _emit("error", {"stage": "validation", "iteration": iteration, "message": str(e)})
            break

        vr = state.validation_result
        if vr and vr.status == "PASS":
            passed = True
            critic_feedback = []
            break
        else:
            # Extract critic feedback for next iteration
            critic_feedback = (vr.critic_feedback if vr else []) or [
                "Review the implementation and fix any logical errors."
            ]
            yield _emit(
                "iteration_failed",
                {
                    "iteration": iteration,
                    "feedback": critic_feedback,
                    "tests_passed": vr.tests_passed if vr else 0,
                    "tests_failed": vr.tests_failed if vr else 0,
                },
            )

    elapsed = round(time.monotonic() - start_time, 2)
    state.final_status = "pass" if passed else "fail"
    state.pipeline_log.append(
        f"[Pipeline] Finished in {elapsed}s. Status: {state.final_status.upper()}"
    )

    yield _emit(
        "pipeline_completed",
        {
            **_state_snapshot(state),
            "elapsed_seconds": elapsed,
            "passed": passed,
            "total_iterations": state.iteration_number,
        },
    )
