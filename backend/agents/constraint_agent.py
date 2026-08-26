"""
agents/constraint_agent.py — Module 1: Constraint Analyzer & Problem Parser.

Combines deterministic regex-based parsing for common constraint patterns
with LLM-based semantic analysis for problem type identification.
"""
import logging
import re
from typing import Optional

from backend.models.analysis import ConstraintAnalysis, ComplexityOption
from backend.models.validation import ProblemState
from backend.services.llm_service import call_llm_json

logger = logging.getLogger(__name__)

# ─── Deterministic complexity inference ────────────────────────────────────

def _infer_complexity(n: Optional[int]) -> tuple[str, list[ComplexityOption]]:
    """
    Given the main constraint N, infer which complexity classes are feasible.
    Based on standard competitive programming rules of thumb (10^8 ops/sec budget).
    """
    if n is None:
        return "Unknown", []

    options = []

    # O(1), O(log N) — always feasible
    options.append(ComplexityOption(notation="O(1)", feasible=True, reason="Always feasible"))
    options.append(ComplexityOption(notation="O(log N)", feasible=True, reason="Always feasible"))

    if n <= 10 ** 7:
        options.append(ComplexityOption(notation="O(N)", feasible=True, reason=f"N={n:,} fits comfortably"))
    else:
        options.append(ComplexityOption(notation="O(N)", feasible=True, reason=f"N={n:,} — tight but feasible"))

    if n <= 10 ** 6:
        options.append(ComplexityOption(notation="O(N log N)", feasible=True, reason=f"N={n:,} log N ≈ {n * 20:,} ops"))
    elif n <= 5 * 10 ** 6:
        options.append(ComplexityOption(notation="O(N log N)", feasible=True, reason=f"N={n:,} log N ≈ {int(n * 23):,} ops — marginal"))
    else:
        options.append(ComplexityOption(notation="O(N log N)", feasible=n * 25 <= 10 ** 9, reason=f"N={n:,} log N ≈ {int(n * 25):,} ops"))

    if n <= 3000:
        options.append(ComplexityOption(notation="O(N²)", feasible=True, reason=f"N²={n**2:,} ops"))
    elif n <= 10000:
        options.append(ComplexityOption(notation="O(N²)", feasible=False, reason=f"N²={n**2:,} — likely TLE for large N"))
    else:
        options.append(ComplexityOption(notation="O(N²)", feasible=False, reason=f"N²={n**2:,} — TLE"))

    if n <= 300:
        options.append(ComplexityOption(notation="O(N³)", feasible=True, reason=f"N³={n**3:,} ops"))
    else:
        options.append(ComplexityOption(notation="O(N³)", feasible=False, reason=f"N³={n**3:,} — TLE"))

    if n <= 20:
        options.append(ComplexityOption(notation="O(2^N)", feasible=True, reason="Bitmask DP feasible"))
    else:
        options.append(ComplexityOption(notation="O(2^N)", feasible=False, reason=f"2^{n} — infeasible"))

    # Recommend the tightest feasible one
    order = ["O(1)", "O(log N)", "O(N)", "O(N log N)", "O(N sqrt N)", "O(N²)", "O(N³)", "O(2^N)"]
    feasible = [o.notation for o in options if o.feasible]
    recommended = feasible[-1] if feasible else "O(N log N)"

    return recommended, options


def _parse_number(raw: str) -> Optional[int]:
    """
    Parse a raw constraint number string into an integer.
    Handles: 200000, 2*10^5, 2⋅10^5, 2·10^5, 2×10^5, 2e5, 2E5
    """
    try:
        raw = raw.strip()
        # Middle dot variants used by Codeforces: ⋅ · •
        raw = raw.replace('\u22c5', '*').replace('\u00b7', '*').replace('\u2022', '*')
        # × and x as multiply
        raw = raw.replace('\u00d7', '*').replace('\u2715', '*')
        # Remove spaces
        raw = raw.replace(' ', '')
        # Handle scientific notation: 2e5 → 2*10**5
        raw = re.sub(r'([0-9])([eE])([0-9]+)', r'\1*10**\3', raw)
        # Handle caret: 10^5 → 10**5
        raw = raw.replace('^', '**')
        # Evaluate safely (only digits, *, **, +, -)
        if re.match(r'^[\d\*\+\-\.]+$', raw):
            return int(eval(raw))
    except Exception:
        pass
    return None


def _extract_n_upper_bound(text: str) -> Optional[int]:
    """
    Extract the upper bound of N from a constraint like:
      - n ≤ 2⋅10^5
      - 1 ≤ n ≤ 2⋅10^5
      - n <= 200000
      - N≤2*10^5
    Always returns the UPPER (largest) bound, not a lower bound like 1 or 3.
    """
    # Pattern: optional lower bound, then n/N, then ≤/<=, then upper bound expression
    # Upper bound expression: digits, *, ^, ⋅, ·, ×, e/E for scientific notation, spaces
    upper_pat = re.compile(
        r'[Nn]\s*[≤<][=]?\s*'                          # n ≤  or  n <=
        r'([\d\s\*\^\u22c5\u00b7\u00d7\u2715eE\+]+)',  # upper bound expr
        re.UNICODE
    )
    # Also handle reversed: upper ≥ n
    upper_pat_rev = re.compile(
        r'([\d\s\*\^\u22c5\u00b7\u00d7\u2715eE\+]+)'
        r'\s*[≥>][=]?\s*[Nn](?!\w)',
        re.UNICODE
    )

    candidates = []

    for m in upper_pat.finditer(text):
        val = _parse_number(m.group(1))
        if val is not None and val > 1:
            candidates.append(val)

    for m in upper_pat_rev.finditer(text):
        val = _parse_number(m.group(1))
        if val is not None and val > 1:
            candidates.append(val)

    # Return the largest candidate (the actual upper bound)
    return max(candidates) if candidates else None


def _extract_constraints(text: str) -> dict:
    """Deterministic regex extraction of common constraint variables."""
    result = {}

    # N bound — always extract the UPPER bound
    n_val = _extract_n_upper_bound(text)
    if n_val is not None:
        result["n"] = n_val

    # M bound
    m_match = re.search(
        r'[Mm]\s*[≤<][=]?\s*([\d\s\*\^\u22c5\u00b7\u00d7\u2715eE\+]+)',
        text, re.UNICODE
    )
    if m_match:
        val = _parse_number(m_match.group(1))
        if val is not None and val > 1:
            result["m"] = val

    # K bound
    k_match = re.search(
        r'[Kk]\s*[≤<][=]?\s*([\d\s\*\^\u22c5\u00b7\u00d7\u2715eE\+]+)',
        text, re.UNICODE
    )
    if k_match:
        val = _parse_number(k_match.group(1))
        if val is not None and val > 1:
            result["k"] = val

    # Time limit
    tl_match = re.search(r"[Tt]ime\s+[Ll]imit[:\s]+(\d+(?:\.\d+)?)\s*(?:second|sec|s)", text)
    if tl_match:
        result["time_limit"] = float(tl_match.group(1))

    # Memory limit
    ml_match = re.search(r"[Mm]emory\s+[Ll]imit[:\s]+(\d+)\s*(?:MB|mb|megabytes?)", text)
    if ml_match:
        result["memory_limit"] = int(ml_match.group(1))

    return result



# ─── LLM-backed semantic analysis ──────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert competitive programmer and algorithm analyst.
Your task is to analyze a competitive programming problem statement and extract structured information.
Respond ONLY with valid JSON matching the schema provided. Do not include any explanation outside the JSON."""

USER_PROMPT_TEMPLATE = """Analyze this competitive programming problem:

{problem}

Already extracted via regex:
- N bound: {n_bound}
- Time limit: {time_limit}s
- Memory limit: {memory_limit}MB

Return a JSON object with these fields:
{{
  "problem_type": "one of: Array, String, Graph, Tree, DP, Math, Geometry, Greedy, Sorting, Binary Search, Number Theory, Combinatorics, Data Structure, Game Theory, Other",
  "identified_topics": ["list", "of", "relevant", "algorithms/topics"],
  "variables": {{"N": "meaning of N", "M": "meaning of M if present"}},
  "edge_cases": ["list of important edge cases to test"],
  "algorithmic_restrictions": ["any explicit restrictions like no sorting, no extra memory"],
  "raw_summary": "2-3 sentence summary of what the problem asks",
  "sample_test_cases": [
    {{"input": "...", "expected_output": "...", "label": "Sample 1"}},
    {{"input": "...", "expected_output": "...", "label": "Sample 2"}}
  ]
}}"""


def run(state: ProblemState) -> ProblemState:
    """
    Module 1 — Constraint Analyzer.
    Deterministic parsing + LLM semantic analysis.
    """
    state.pipeline_log.append("[Constraint Analyzer] Started")
    problem = state.problem_statement

    # Step 1: Deterministic extraction
    extracted = _extract_constraints(problem)
    n_bound = extracted.get("n")
    m_bound = extracted.get("m")
    k_bound = extracted.get("k")
    time_limit = extracted.get("time_limit", 1.0)
    memory_limit = extracted.get("memory_limit", 256)

    required_complexity, complexity_options = _infer_complexity(n_bound)

    state.pipeline_log.append(
        f"[Constraint Analyzer] Detected N={n_bound}, time={time_limit}s, mem={memory_limit}MB"
    )
    state.pipeline_log.append(
        f"[Constraint Analyzer] Required complexity: {required_complexity}"
    )

    # Step 2: LLM semantic analysis
    try:
        llm_result = call_llm_json(
            SYSTEM_PROMPT,
            USER_PROMPT_TEMPLATE.format(
                problem=problem[:3000],
                n_bound=n_bound or "unknown",
                time_limit=time_limit,
                memory_limit=memory_limit,
            ),
        )
    except Exception as e:
        logger.warning(f"LLM constraint analysis failed: {e}. Using deterministic results only.")
        llm_result = {}

    # Extract sample test cases for later use
    if "sample_test_cases" in llm_result and isinstance(llm_result["sample_test_cases"], list):
        state.sample_test_cases = llm_result["sample_test_cases"]

    # Build ConstraintAnalysis
    from backend.models.analysis import ConstraintAnalysis
    analysis = ConstraintAnalysis(
        problem_type=llm_result.get("problem_type", "Unknown"),
        n_bound=n_bound,
        m_bound=m_bound,
        k_bound=k_bound,
        time_limit_seconds=time_limit,
        memory_limit_mb=memory_limit,
        required_complexity=required_complexity,
        feasible_complexities=complexity_options,
        identified_topics=llm_result.get("identified_topics", []),
        variables=llm_result.get("variables", {}),
        edge_cases=llm_result.get("edge_cases", []),
        algorithmic_restrictions=llm_result.get("algorithmic_restrictions", []),
        raw_summary=llm_result.get("raw_summary", ""),
    )

    state.constraint_analysis = analysis
    state.pipeline_log.append(
        f"[Constraint Analyzer] Completed. Topics: {analysis.identified_topics}"
    )
    return state
