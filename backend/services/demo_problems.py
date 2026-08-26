"""
Demo problems for the framework demonstration mode.
Each includes a problem statement, expected algorithm, and test cases.
"""
from typing import Optional

DEMO_PROBLEMS: dict[str, dict] = {
    "dp_fibonacci": {
        "id": "dp_fibonacci",
        "title": "Fibonacci Sum (DP)",
        "category": "Dynamic Programming",
        "difficulty": "Easy",
        "expected_algorithm": "Dynamic Programming",
        "description": "Classic DP — demonstrates state definition and memoization.",
        "statement": """You are given an integer N (1 ≤ N ≤ 10^6). 
Compute the N-th Fibonacci number modulo 10^9+7.

The Fibonacci sequence is defined as:
- F(1) = 1
- F(2) = 1  
- F(N) = F(N-1) + F(N-2) for N > 2

Input format:
A single integer N.

Output format:
A single integer: F(N) mod (10^9 + 7).

Time Limit: 1 second
Memory Limit: 256 MB

Example:
Input:
10
Output:
55

Input:
1
Output:
1

Input:
2
Output:
1""",
        "sample_test_cases": [
            {"label": "Sample 1", "input": "10\n", "expected_output": "55"},
            {"label": "Sample 2", "input": "1\n", "expected_output": "1"},
            {"label": "Sample 3", "input": "2\n", "expected_output": "1"},
        ],
        "hidden_test_cases": [
            {"label": "Hidden: N=20", "input": "20\n", "expected_output": "6765"},
            {"label": "Hidden: N=50", "input": "50\n", "expected_output": "832040"},
            {"label": "Hidden: Large", "input": "1000000\n", "expected_output": "517691607"},
        ],
    },

    "graph_bfs": {
        "id": "graph_bfs",
        "title": "Shortest Path in Grid (BFS)",
        "category": "Graph",
        "difficulty": "Medium",
        "expected_algorithm": "BFS",
        "description": "BFS shortest path — demonstrates graph traversal.",
        "statement": """You are given an N×M grid where '.' represents an open cell and '#' represents a wall.
Find the shortest path (in steps) from the top-left corner (0,0) to the bottom-right corner (N-1, M-1).
You can move up, down, left, right. If no path exists, output -1.

1 ≤ N, M ≤ 1000
The start and end cells are always '.'.

Input format:
First line: N M
Next N lines: M characters each ('.' or '#').

Output format:
Minimum number of steps, or -1 if unreachable.

Time Limit: 2 seconds
Memory Limit: 256 MB

Example:
Input:
3 3
...
.#.
...
Output:
4

Input:
2 2
.#
#.
Output:
-1""",
        "sample_test_cases": [
            {"label": "Sample 1", "input": "3 3\n...\n.#.\n...\n", "expected_output": "4"},
            {"label": "Sample 2", "input": "2 2\n.#\n#.\n", "expected_output": "-1"},
        ],
        "hidden_test_cases": [
            {"label": "Hidden: 1x1", "input": "1 1\n.\n", "expected_output": "0"},
            {"label": "Hidden: All open", "input": "2 3\n...\n...\n", "expected_output": "3"},
        ],
    },

    "binary_search": {
        "id": "binary_search",
        "title": "Kth Smallest in Sorted Matrix (Binary Search)",
        "category": "Binary Search",
        "difficulty": "Medium",
        "expected_algorithm": "Binary Search",
        "description": "Binary search on answer — demonstrates search space reduction.",
        "statement": """You are given a sorted array of N integers (0-indexed) and an integer K (1 ≤ K ≤ N).
Find the K-th smallest element (1-indexed).

1 ≤ N ≤ 10^5
1 ≤ K ≤ N
Elements can be negative. Array is sorted in non-decreasing order.

Input format:
First line: N K
Second line: N space-separated integers (sorted).

Output format:
The K-th smallest element.

Time Limit: 1 second
Memory Limit: 256 MB

Example:
Input:
5 3
1 3 5 7 9
Output:
5

Input:
4 1
-5 -1 0 3
Output:
-5""",
        "sample_test_cases": [
            {"label": "Sample 1", "input": "5 3\n1 3 5 7 9\n", "expected_output": "5"},
            {"label": "Sample 2", "input": "4 1\n-5 -1 0 3\n", "expected_output": "-5"},
        ],
        "hidden_test_cases": [
            {"label": "Hidden: K=N", "input": "5 5\n1 3 5 7 9\n", "expected_output": "9"},
            {"label": "Hidden: single", "input": "1 1\n42\n", "expected_output": "42"},
        ],
    },

    "dp_knapsack": {
        "id": "dp_knapsack",
        "title": "0/1 Knapsack (DP with Critic Recovery)",
        "category": "Dynamic Programming",
        "difficulty": "Medium",
        "expected_algorithm": "0/1 Knapsack DP",
        "description": "Classic 0/1 Knapsack — first attempt may use wrong DP direction, critic loop demonstrates recovery.",
        "statement": """You have N items and a knapsack with capacity W.
Each item i has weight w[i] and value v[i].
Select items to maximize total value without exceeding weight W.
Each item can be taken at most once.

1 ≤ N ≤ 100
1 ≤ W ≤ 1000
1 ≤ w[i], v[i] ≤ 100

Input format:
First line: N W
Next N lines: w[i] v[i]

Output format:
Maximum achievable value.

Time Limit: 1 second
Memory Limit: 256 MB

Example:
Input:
4 5
1 1
2 6
3 10
5 15
Output:
16

Input:
3 10
5 10
4 40
3 30
Output:
70""",
        "sample_test_cases": [
            {"label": "Sample 1", "input": "4 5\n1 1\n2 6\n3 10\n5 15\n", "expected_output": "16"},
            {"label": "Sample 2", "input": "3 10\n5 10\n4 40\n3 30\n", "expected_output": "70"},
        ],
        "hidden_test_cases": [
            {"label": "Hidden: All fit", "input": "2 100\n1 50\n2 50\n", "expected_output": "100"},
            {"label": "Hidden: None fit", "input": "2 1\n5 100\n6 200\n", "expected_output": "0"},
        ],
    },
}


def get_demo_problem(demo_id: str) -> Optional[dict]:
    return DEMO_PROBLEMS.get(demo_id)


def list_demo_problems() -> list[dict]:
    return [
        {
            "id": v["id"],
            "title": v["title"],
            "category": v["category"],
            "difficulty": v["difficulty"],
            "expected_algorithm": v["expected_algorithm"],
            "description": v["description"],
        }
        for v in DEMO_PROBLEMS.values()
    ]
