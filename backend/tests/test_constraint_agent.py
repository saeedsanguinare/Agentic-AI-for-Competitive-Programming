"""
tests/test_constraint_agent.py — Unit tests for constraint extraction and complexity inference.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.agents.constraint_agent import _extract_constraints, _infer_complexity
from backend.models.validation import ProblemState


def test_extract_n_bound_simple():
    result = _extract_constraints("N <= 100000")
    assert result.get("n") == 100000, f"Expected 100000, got {result.get('n')}"


def test_extract_n_bound_exponential():
    result = _extract_constraints("N <= 2*10^5")
    assert result.get("n") == 200000, f"Expected 200000, got {result.get('n')}"


def test_extract_time_limit():
    result = _extract_constraints("Time Limit: 2 seconds")
    assert result.get("time_limit") == 2.0, f"Expected 2.0, got {result.get('time_limit')}"


def test_extract_memory_limit():
    result = _extract_constraints("Memory Limit: 256 MB")
    assert result.get("memory_limit") == 256, f"Expected 256, got {result.get('memory_limit')}"


def test_complexity_small_n():
    complexity, opts = _infer_complexity(1000)
    notation_map = {o.notation: o.feasible for o in opts}
    assert notation_map.get("O(N²)", False), "O(N²) should be feasible for N=1000"
    assert notation_map.get("O(N log N)", False), "O(N log N) should be feasible"


def test_complexity_large_n():
    complexity, opts = _infer_complexity(200000)
    notation_map = {o.notation: o.feasible for o in opts}
    assert not notation_map.get("O(N²)", True), "O(N²) should be infeasible for N=200000"
    assert notation_map.get("O(N log N)", False), "O(N log N) should be feasible"


def test_complexity_very_large_n():
    complexity, opts = _infer_complexity(10**7)
    notation_map = {o.notation: o.feasible for o in opts}
    assert not notation_map.get("O(N²)", True), "O(N²) infeasible for N=10^7"


def test_problem_state_model():
    state = ProblemState(
        session_id="test-123",
        problem_statement="Test problem",
        max_iterations=3,
    )
    assert state.session_id == "test-123"
    assert state.iteration_number == 0
    assert state.final_status == "pending"


if __name__ == "__main__":
    tests = [
        test_extract_n_bound_simple,
        test_extract_n_bound_exponential,
        test_extract_time_limit,
        test_extract_memory_limit,
        test_complexity_small_n,
        test_complexity_large_n,
        test_complexity_very_large_n,
        test_problem_state_model,
    ]
    passed = 0
    failed = 0
    for t in tests:
        try:
            t()
            print(f"  ✓ {t.__name__}")
            passed += 1
        except Exception as e:
            print(f"  ✗ {t.__name__}: {e}")
            failed += 1

    print(f"\n{passed} passed, {failed} failed")
