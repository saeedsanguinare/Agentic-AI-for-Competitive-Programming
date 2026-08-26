"""
tests/test_execution_service.py — Unit tests for the C++ execution sandbox.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.services.execution_service import compile_cpp, run_binary, execute_against_tests


HELLO_WORLD = """
#include <iostream>
using namespace std;
int main() {
    cout << "Hello, World!" << endl;
    return 0;
}
"""

ECHO_PROGRAM = """
#include <iostream>
using namespace std;
int main() {
    int n;
    cin >> n;
    cout << n * 2 << endl;
    return 0;
}
"""

INFINITE_LOOP = """
#include <iostream>
using namespace std;
int main() {
    while(true) {}
    return 0;
}
"""

COMPILE_ERROR = """
#include <iostream>
int main() {
    invalid syntax here;
    return 0;
}
"""


def test_compile_success():
    result = compile_cpp(HELLO_WORLD)
    assert result.success, f"Expected compilation success, got: {result.stderr}"


def test_compile_failure():
    result = compile_cpp(COMPILE_ERROR)
    assert not result.success, "Expected compilation failure"
    assert len(result.stderr) > 0, "Expected error message"


def test_execution_correct_output():
    compilation, tests = execute_against_tests(
        ECHO_PROGRAM,
        [{"label": "Test 1", "input": "5\n", "expected_output": "10"}],
    )
    assert compilation.success, "Should compile"
    assert len(tests) == 1
    assert tests[0].passed, f"Expected pass, got output: {tests[0].actual_output}"


def test_execution_wrong_output():
    compilation, tests = execute_against_tests(
        ECHO_PROGRAM,
        [{"label": "Test 1", "input": "5\n", "expected_output": "999"}],
    )
    assert compilation.success, "Should compile"
    assert len(tests) == 1
    assert not tests[0].passed, "Expected failure with wrong expected output"


def test_execution_timeout():
    compilation, tests = execute_against_tests(
        INFINITE_LOOP,
        [{"label": "Timeout Test", "input": "", "expected_output": ""}],
    )
    # Should compile but timeout during execution
    if compilation.success:
        assert len(tests) == 1
        # Timeout means error in stderr or negative exit code
        t = tests[0]
        assert not t.passed or "timed out" in t.error.lower() or t.error != "", \
            "Infinite loop should not pass or should have timeout error"


if __name__ == "__main__":
    tests_list = [
        test_compile_success,
        test_compile_failure,
        test_execution_correct_output,
        test_execution_wrong_output,
        test_execution_timeout,
    ]
    passed = 0
    failed = 0
    for t in tests_list:
        try:
            t()
            print(f"  ✓ {t.__name__}")
            passed += 1
        except Exception as e:
            print(f"  ✗ {t.__name__}: {e}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed")
