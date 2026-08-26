"""
agents/reasoning_agent.py — Module 3: Reasoning & Planning Agent.
Produces a structured plan (NOT raw chain-of-thought).
Receives constraint analysis + selected strategy as context.
"""
import logging

from backend.models.solution import ReasoningPlan
from backend.models.validation import ProblemState
from backend.services.llm_service import call_llm_json

logger = logging.getLogger(__name__)

REASONING_SYSTEM = """You are an expert competitive programmer and algorithm designer.
Produce a structured algorithmic plan for solving the given problem.
Base your plan on the provided constraint analysis and selected strategy.
Do NOT expose internal chain-of-thought. Return ONLY a structured JSON plan.
Be precise, concise, and technically accurate."""

REASONING_USER = """Problem:
{problem}

Constraint Analysis:
- Problem type: {problem_type}
- N bound: {n_bound}
- Required complexity: {required_complexity}
- Identified topics: {topics}
- Edge cases: {edge_cases}

Selected Strategy: {strategy}
Strategy rationale: {rationale}
Strategy description: {strategy_desc}

{critic_feedback_section}

Produce a JSON reasoning plan:
{{
  "interpretation": "what the problem is asking in precise terms",
  "key_observation": "the critical insight that makes this solvable",
  "algorithm": "name of the specific algorithm",
  "why_algorithm_fits": "why this algorithm satisfies the constraints",
  "state_definition": "if DP: define dp[i][j]=... else describe key state",
  "transition": "recurrence or key algorithmic transitions",
  "data_structures": ["list", "of", "data structures needed"],
  "pseudocode": "clear step-by-step pseudocode",
  "time_complexity": "O(...) with brief justification",
  "space_complexity": "O(...) with brief justification",
  "edge_cases": ["edge cases this plan handles"],
  "potential_pitfalls": ["common mistakes to avoid in implementation"]
}}"""


def _build_critic_section(critic_feedback: list[str]) -> str:
    if not critic_feedback:
        return ""
    items = "\n".join(f"- {f}" for f in critic_feedback)
    return f"\nCritic feedback from previous iteration (fix these):\n{items}\n"


def run(state: ProblemState, critic_feedback: list[str] = None) -> ProblemState:
    """
    Module 3 — Reasoning & Planning Agent.
    On re-entry (revision), incorporates critic feedback.
    """
    iteration = state.iteration_number
    state.pipeline_log.append(f"[Reasoning Agent] Started (iteration {iteration})")

    analysis = state.constraint_analysis
    strategy = state.strategy_retrieval

    # Build strategy description
    strategy_desc = ""
    if strategy and strategy.retrieved:
        for s in strategy.retrieved:
            if s.name == strategy.selected_strategy:
                strategy_desc = s.description
                break
        if not strategy_desc and strategy.retrieved:
            strategy_desc = strategy.retrieved[0].description

    try:
        result = call_llm_json(
            REASONING_SYSTEM,
            REASONING_USER.format(
                problem=state.problem_statement[:2500],
                problem_type=getattr(analysis, "problem_type", "Unknown") if analysis else "Unknown",
                n_bound=getattr(analysis, "n_bound", "unknown") if analysis else "unknown",
                required_complexity=getattr(analysis, "required_complexity", "") if analysis else "",
                topics=getattr(analysis, "identified_topics", []) if analysis else [],
                edge_cases=getattr(analysis, "edge_cases", []) if analysis else [],
                strategy=getattr(strategy, "selected_strategy", "DP") if strategy else "DP",
                rationale=getattr(strategy, "selection_rationale", "") if strategy else "",
                strategy_desc=strategy_desc[:300],
                critic_feedback_section=_build_critic_section(critic_feedback or []),
            ),
        )
    except Exception as e:
        logger.error(f"Reasoning agent LLM call failed: {e}")
        result = {
            "interpretation": "Failed to generate plan.",
            "key_observation": str(e),
            "algorithm": "Unknown",
            "why_algorithm_fits": "",
            "state_definition": "",
            "transition": "",
            "data_structures": [],
            "pseudocode": "// Plan generation failed",
            "time_complexity": "Unknown",
            "space_complexity": "Unknown",
            "edge_cases": [],
            "potential_pitfalls": [],
        }

    plan = ReasoningPlan(
        interpretation=result.get("interpretation", ""),
        key_observation=result.get("key_observation", ""),
        algorithm=result.get("algorithm", ""),
        why_algorithm_fits=result.get("why_algorithm_fits", ""),
        state_definition=result.get("state_definition", ""),
        transition=result.get("transition", ""),
        data_structures=result.get("data_structures", []),
        pseudocode=result.get("pseudocode", ""),
        time_complexity=result.get("time_complexity", ""),
        space_complexity=result.get("space_complexity", ""),
        edge_cases=result.get("edge_cases", []),
        potential_pitfalls=result.get("potential_pitfalls", []),
    )

    state.reasoning_plan = plan
    state.pipeline_log.append(
        f"[Reasoning Agent] Plan: {plan.algorithm} | {plan.time_complexity}"
    )
    return state
