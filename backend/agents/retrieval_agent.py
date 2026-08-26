"""
agents/retrieval_agent.py — Module 2: Retrieval-Augmented Strategy Engine.
Queries the knowledge base using semantic similarity and selects the best strategy.
"""
import logging

from backend.models.strategy import StrategyRetrieval, RetrievedStrategy
from backend.models.validation import ProblemState
from backend.services.retrieval_service import retrieve_strategies
from backend.services.llm_service import call_llm_json

logger = logging.getLogger(__name__)

SELECTION_SYSTEM = """You are an expert competitive programmer.
Given a problem analysis and a set of candidate algorithm strategies retrieved from a knowledge base,
select the best strategy and explain why. Return ONLY valid JSON."""

SELECTION_USER = """Problem analysis:
- Type: {problem_type}
- N bound: {n_bound}
- Required complexity: {required_complexity}
- Identified topics: {topics}
- Summary: {summary}

Retrieved strategies (by similarity score):
{strategies_text}

Return JSON:
{{
  "selected_strategy": "name of selected strategy",
  "selection_rationale": "2-3 sentences explaining why this strategy fits the constraints"
}}"""


def run(state: ProblemState) -> ProblemState:
    """Module 2 — Retrieval-Augmented Strategy Engine."""
    state.pipeline_log.append("[Retrieval Agent] Started")

    analysis = state.constraint_analysis
    if not analysis:
        state.pipeline_log.append("[Retrieval Agent] No constraint analysis found — skipping")
        return state

    # Build a rich query from the constraint analysis
    topics_str = " ".join(getattr(analysis, "identified_topics", []))
    query = (
        f"{getattr(analysis, 'problem_type', '')} "
        f"{getattr(analysis, 'raw_summary', '')} "
        f"{topics_str} "
        f"required complexity {getattr(analysis, 'required_complexity', '')}"
    ).strip()

    state.pipeline_log.append(f"[Retrieval Agent] Query: {query[:100]}...")

    retrieved = retrieve_strategies(query)

    if not retrieved:
        state.pipeline_log.append("[Retrieval Agent] Warning: empty retrieval results")
        # Provide a reasonable fallback
        retrieved = [
            RetrievedStrategy(
                name="Dynamic Programming",
                description="General-purpose DP fallback",
                when_to_use="When the problem has overlapping subproblems",
                complexity="O(N²) typical",
                similarity_score=0.5,
            )
        ]

    state.pipeline_log.append(
        f"[Retrieval Agent] Retrieved {len(retrieved)} strategies. "
        f"Top: {retrieved[0].name} ({retrieved[0].similarity_score:.2f})"
    )

    # Ask LLM to select the best strategy
    strategies_text = "\n".join(
        f"{i+1}. {s.name} (score={s.similarity_score:.2f}): {s.description[:100]}"
        for i, s in enumerate(retrieved)
    )

    try:
        selection = call_llm_json(
            SELECTION_SYSTEM,
            SELECTION_USER.format(
                problem_type=getattr(analysis, "problem_type", ""),
                n_bound=getattr(analysis, "n_bound", "unknown"),
                required_complexity=getattr(analysis, "required_complexity", ""),
                topics=getattr(analysis, "identified_topics", []),
                summary=getattr(analysis, "raw_summary", "")[:500],
                strategies_text=strategies_text,
            ),
        )
    except Exception as e:
        logger.warning(f"Strategy selection LLM call failed: {e}")
        selection = {"selected_strategy": retrieved[0].name, "selection_rationale": "Top-ranked by similarity."}

    state.strategy_retrieval = StrategyRetrieval(
        retrieved=retrieved,
        selected_strategy=selection.get("selected_strategy", retrieved[0].name),
        selection_rationale=selection.get("selection_rationale", ""),
    )

    state.pipeline_log.append(
        f"[Retrieval Agent] Selected: {state.strategy_retrieval.selected_strategy}"
    )
    return state
