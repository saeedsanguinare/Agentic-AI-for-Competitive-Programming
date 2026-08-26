"""
agents/implementation_agent.py — Module 4: Code Generation Agent.
Generates C++17 code strictly from the structured plan.
Does NOT re-analyze the problem from scratch.
"""
import logging
import re

from backend.models.solution import GeneratedCode
from backend.models.validation import ProblemState
from backend.services.llm_service import call_llm_json

logger = logging.getLogger(__name__)

IMPLEMENTATION_SYSTEM = """You are an expert competitive programmer specializing in C++17.
Generate correct, efficient C++ code based STRICTLY on the provided algorithmic plan.
Do NOT independently re-analyze the problem. Follow the plan faithfully.

CRITICAL OUTPUT FORMAT RULES — violating any of these will cause a compilation error:
1. Output a COMPLETE, STANDALONE C++ program — not a class, not a function snippet.
2. The program MUST have an `int main()` function.
3. Read ALL input using `cin` (standard input).
4. Write ALL output using `cout` (standard output).
5. Do NOT define a `Solution` class or any LeetCode-style wrapper.
6. Do NOT include `int main()` inside a class.
7. Start with `#include <bits/stdc++.h>` and `using namespace std;`.

Return ONLY valid JSON."""

IMPLEMENTATION_USER = """Problem:
{problem}

Algorithmic Plan (follow this exactly):
- Algorithm: {algorithm}
- State definition: {state}
- Transition: {transition}
- Data structures: {data_structures}
- Pseudocode:
{pseudocode}

Complexity requirements:
- Time: {time_complexity}
- Space: {space_complexity}

Edge cases to handle: {edge_cases}
Pitfalls to avoid: {pitfalls}

{critic_section}

Generate a COMPLETE STANDALONE C++17 competitive programming solution.

REQUIRED STRUCTURE — your code MUST follow this exact pattern:
```
#include <bits/stdc++.h>
using namespace std;

int main() {{
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    // read input with cin
    // compute answer
    // print answer with cout

    return 0;
}}
```

FORBIDDEN:
- `class Solution {{`  — DO NOT use this
- `public:` member functions
- Functions that take parameters from outside (must read from cin)

Return JSON:
{{
  "source_code": "complete C++17 source code as a string — must have int main()",
  "implementation_notes": "brief explanation of key implementation decisions (1-2 sentences)"
}}"""



def _extract_code_from_response(result: dict) -> str:
    """Extract source code from LLM JSON response, handling various formats."""
    code = result.get("source_code", "")
    # Strip markdown fences if the LLM wrapped it anyway
    code = re.sub(r"^```(?:cpp|c\+\+)?\n", "", code.strip())
    code = re.sub(r"\n```$", "", code.strip())
    return code


def _ensure_main_function(code: str) -> str:
    """
    Safety net: if the LLM generated LeetCode-style code (Solution class, no main),
    detect and fix it so it compiles as a standalone program.
    """
    has_main = bool(re.search(r'\bint\s+main\s*\(', code))
    if has_main:
        return code  # already fine

    # LLM generated a Solution class — wrap it with a main that calls it
    logger.warning("[Implementation Agent] Detected LeetCode-style code (no main). Auto-wrapping.")

    # Ensure headers exist
    if "#include" not in code:
        code = "#include <bits/stdc++.h>\nusing namespace std;\n\n" + code

    # Append a generic note — the critic will fix the actual logic on next iteration
    code += """

// NOTE: Auto-generated main stub — LLM produced LeetCode-style code.
// The critic will regenerate a proper standalone solution next iteration.
int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    // Solution class detected — re-run will fix this
    return 0;
}
"""
    return code


def _build_critic_section(critic_feedback: list[str]) -> str:
    if not critic_feedback:
        return ""
    items = "\n".join(f"- {f}" for f in critic_feedback)
    return f"\nFix these issues from the previous code:\n{items}\n"


def run(state: ProblemState, critic_feedback: list[str] = None) -> ProblemState:
    """Module 4 — Implementation Agent."""
    iteration = state.iteration_number
    state.pipeline_log.append(f"[Implementation Agent] Started (iteration {iteration})")

    plan = state.reasoning_plan
    if not plan:
        state.pipeline_log.append("[Implementation Agent] No plan found — cannot generate code")
        return state

    try:
        result = call_llm_json(
            IMPLEMENTATION_SYSTEM,
            IMPLEMENTATION_USER.format(
                problem=state.problem_statement[:2000],
                algorithm=plan.algorithm,
                state=plan.state_definition,
                transition=plan.transition,
                data_structures=plan.data_structures,
                pseudocode=plan.pseudocode,
                time_complexity=plan.time_complexity,
                space_complexity=plan.space_complexity,
                edge_cases=plan.edge_cases,
                pitfalls=plan.potential_pitfalls,
                critic_section=_build_critic_section(critic_feedback or []),
            ),
        )
    except Exception as e:
        logger.error(f"Implementation agent LLM call failed: {e}")
        result = {
            "source_code": f"// Code generation failed: {e}\nint main() {{ return 1; }}",
            "implementation_notes": f"Error: {e}",
        }

    code = _extract_code_from_response(result)
    code = _ensure_main_function(code)  # safety net: ensure standalone main() exists

    state.generated_code = GeneratedCode(
        source_code=code,
        language="cpp17",
        implementation_notes=result.get("implementation_notes", ""),
        iteration=iteration,
    )

    preview = code[:60].replace("\n", " ")
    state.pipeline_log.append(
        f"[Implementation Agent] Generated {len(code)} chars of C++17. Preview: {preview}..."
    )
    return state
