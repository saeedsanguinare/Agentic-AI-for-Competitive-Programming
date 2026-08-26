"""
scripts/seed_knowledge_base.py — Populate ChromaDB with algorithm strategies.
Run once before starting the backend.
Usage: python -m scripts.seed_knowledge_base
"""
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.services.retrieval_service import upsert_strategy, get_collection_count

ALGORITHMS = [
    {
        "id": "binary_search",
        "metadata": {
            "name": "Binary Search",
            "description": "Efficiently finds a target value in a sorted array by halving the search space each step.",
            "when_to_use": "When the search space is sorted or monotonic. Use when O(log N) is required over O(N) linear scan.",
            "complexity": "O(log N) time, O(1) space",
            "prerequisites": "sorted array or monotonic predicate",
            "typical_signals": "sorted array|find minimum valid value|maximize minimum|check feasibility|count elements satisfying condition",
            "common_mistakes": "off-by-one errors in lo/hi|incorrect predicate|not handling duplicates",
            "sample_pseudocode": "lo=0, hi=N-1\nwhile lo<=hi:\n  mid=(lo+hi)//2\n  if a[mid]==target: return mid\n  elif a[mid]<target: lo=mid+1\n  else: hi=mid-1",
        },
    },
    {
        "id": "bfs",
        "metadata": {
            "name": "BFS (Breadth-First Search)",
            "description": "Graph traversal using a queue. Finds shortest path in unweighted graphs.",
            "when_to_use": "Shortest path in unweighted graph/grid. Level-order traversal. Minimum steps to reach target.",
            "complexity": "O(V+E) time, O(V) space",
            "prerequisites": "adjacency list or grid representation",
            "typical_signals": "shortest path|minimum steps|unweighted graph|grid movement|level by level",
            "common_mistakes": "forgetting to mark visited|not initializing distance array|wrong grid boundary checks",
            "sample_pseudocode": "queue=[start], dist[start]=0\nwhile queue:\n  v=queue.pop(0)\n  for u in adj[v]:\n    if dist[u]==-1:\n      dist[u]=dist[v]+1\n      queue.append(u)",
        },
    },
    {
        "id": "dfs",
        "metadata": {
            "name": "DFS (Depth-First Search)",
            "description": "Graph traversal using recursion/stack. Explores as far as possible before backtracking.",
            "when_to_use": "Connected components, cycle detection, topological sort, tree problems, backtracking.",
            "complexity": "O(V+E) time, O(V) space",
            "prerequisites": "adjacency list or grid",
            "typical_signals": "connected components|cycle detection|path existence|tree diameter|subtree operations",
            "common_mistakes": "forgetting visited array causing infinite loop|stack overflow on large inputs|wrong base case",
            "sample_pseudocode": "def dfs(v):\n  visited[v]=True\n  for u in adj[v]:\n    if not visited[u]:\n      dfs(u)",
        },
    },
    {
        "id": "dijkstra",
        "metadata": {
            "name": "Dijkstra's Algorithm",
            "description": "Single-source shortest path for weighted graphs with non-negative edges. Uses a priority queue.",
            "when_to_use": "Shortest path in weighted graph with non-negative weights. Network routing.",
            "complexity": "O((V+E) log V) time with priority queue",
            "prerequisites": "weighted graph, non-negative weights",
            "typical_signals": "shortest weighted path|minimum cost|non-negative weights|road network",
            "common_mistakes": "using with negative weights|not relaxing edges correctly|forgetting to update priority queue",
            "sample_pseudocode": "dist[src]=0, pq=[(0,src)]\nwhile pq:\n  d,v=heappop(pq)\n  if d>dist[v]: continue\n  for u,w in adj[v]:\n    if dist[v]+w<dist[u]:\n      dist[u]=dist[v]+w\n      heappush(pq,(dist[u],u))",
        },
    },
    {
        "id": "dp_general",
        "metadata": {
            "name": "Dynamic Programming",
            "description": "Solve complex problems by breaking into overlapping subproblems. Store solutions to avoid recomputation.",
            "when_to_use": "Problem has optimal substructure and overlapping subproblems. Optimization or counting problems.",
            "complexity": "Varies by state space, typically O(N^2) or O(N*W)",
            "prerequisites": "optimal substructure, overlapping subproblems",
            "typical_signals": "maximize|minimize|count ways|overlapping subproblems|memoization|bottom-up table",
            "common_mistakes": "wrong state definition|incorrect base case|integer overflow|wrong transition order",
            "sample_pseudocode": "dp[0]=base_case\nfor i in 1..N:\n  dp[i]=f(dp[i-1], dp[i-2], ...)\nreturn dp[N]",
        },
    },
    {
        "id": "dp_knapsack_01",
        "metadata": {
            "name": "0/1 Knapsack DP",
            "description": "Select items with weights and values to maximize value under weight constraint. Each item used at most once.",
            "when_to_use": "Selection problem where each item can be taken at most once and there is a capacity constraint.",
            "complexity": "O(N*W) time, O(N*W) or O(W) with space optimization",
            "prerequisites": "N items, capacity W",
            "typical_signals": "0/1 selection|weight constraint|maximize value|each item once|subset sum|partition",
            "common_mistakes": "iterating W in wrong direction (must go high to low for 0/1)|integer overflow|off-by-one in W",
            "sample_pseudocode": "dp[0..W]=0\nfor i in 1..N:\n  for w in W..w[i]: # MUST go high to low\n    dp[w]=max(dp[w], dp[w-w[i]]+v[i])\nreturn dp[W]",
        },
    },
    {
        "id": "dp_unbounded_knapsack",
        "metadata": {
            "name": "Unbounded Knapsack DP",
            "description": "Like 0/1 knapsack but each item can be used unlimited times.",
            "when_to_use": "Coin change, cutting rod problem. Each item available infinitely.",
            "complexity": "O(N*W) time, O(W) space",
            "prerequisites": "N item types, capacity W",
            "typical_signals": "unlimited items|coin change|unbounded|can repeat items",
            "common_mistakes": "iterating W in wrong direction (must go low to high for unbounded)",
            "sample_pseudocode": "dp[0..W]=INF, dp[0]=0\nfor i in 1..N:\n  for w in w[i]..W: # low to high\n    dp[w]=min(dp[w], dp[w-w[i]]+1)\nreturn dp[W]",
        },
    },
    {
        "id": "dp_lcs",
        "metadata": {
            "name": "Longest Common Subsequence (LCS)",
            "description": "Find the longest subsequence present in both strings. Classic 2D DP.",
            "when_to_use": "String similarity, edit distance variants, sequence alignment.",
            "complexity": "O(N*M) time and space",
            "prerequisites": "two sequences of length N and M",
            "typical_signals": "longest common|sequence similarity|two strings|edit distance|diff",
            "common_mistakes": "confusing substring vs subsequence|wrong base case initialization",
            "sample_pseudocode": "dp[i][j]=0 for all i,j\nfor i in 1..N:\n  for j in 1..M:\n    if a[i]==b[j]: dp[i][j]=dp[i-1][j-1]+1\n    else: dp[i][j]=max(dp[i-1][j],dp[i][j-1])\nreturn dp[N][M]",
        },
    },
    {
        "id": "prefix_sum",
        "metadata": {
            "name": "Prefix Sum",
            "description": "Precompute cumulative sums for O(1) range sum queries after O(N) preprocessing.",
            "when_to_use": "Multiple range sum queries on static array. 2D variant for matrix queries.",
            "complexity": "O(N) build, O(1) query",
            "prerequisites": "static array (no updates)",
            "typical_signals": "range sum query|subarray sum|cumulative sum|multiple queries|2D range",
            "common_mistakes": "wrong indexing (0-indexed vs 1-indexed)|forgetting to subtract prefix before range",
            "sample_pseudocode": "pre[0]=0\nfor i in 1..N: pre[i]=pre[i-1]+a[i]\nsum(l,r)=pre[r]-pre[l-1]",
        },
    },
    {
        "id": "two_pointers",
        "metadata": {
            "name": "Two Pointers",
            "description": "Use two pointers moving toward each other or in same direction to solve array problems in O(N).",
            "when_to_use": "Sorted array, pair sum, removing duplicates, partition problems.",
            "complexity": "O(N) time",
            "prerequisites": "typically sorted array",
            "typical_signals": "two sum sorted|pair with given sum|sorted array|window|partition|in-place",
            "common_mistakes": "not sorting first|moving both pointers at wrong times|infinite loop",
            "sample_pseudocode": "lo=0, hi=N-1\nwhile lo<hi:\n  if a[lo]+a[hi]==target: found\n  elif a[lo]+a[hi]<target: lo++\n  else: hi--",
        },
    },
    {
        "id": "sliding_window",
        "metadata": {
            "name": "Sliding Window",
            "description": "Maintain a window over an array, expanding/shrinking it to satisfy constraints.",
            "when_to_use": "Maximum/minimum subarray of fixed size. Longest subarray satisfying a constraint.",
            "complexity": "O(N) time",
            "prerequisites": "array or string",
            "typical_signals": "subarray of size k|longest substring|maximum sum window|at most k distinct|minimum window",
            "common_mistakes": "not shrinking window correctly|using O(N) inner operations|wrong condition for shrinking",
            "sample_pseudocode": "l=0, cur=0\nfor r in 0..N-1:\n  add a[r] to window\n  while window invalid:\n    remove a[l], l++\n  ans=max(ans, r-l+1)",
        },
    },
    {
        "id": "dsu",
        "metadata": {
            "name": "Disjoint Set Union (DSU / Union-Find)",
            "description": "Data structure for grouping elements into disjoint sets and querying connectivity efficiently.",
            "when_to_use": "Connected components, Kruskal's MST, cycle detection in undirected graphs, dynamic connectivity.",
            "complexity": "O(α(N)) per operation with path compression and union by rank",
            "prerequisites": "undirected graph or set of elements",
            "typical_signals": "connected components|union find|minimum spanning tree|cycle detection|merge sets",
            "common_mistakes": "no path compression|no union by rank|applying to directed graph",
            "sample_pseudocode": "parent[i]=i, rank[i]=0\ndef find(x): return x if parent[x]==x else find(parent[x])\ndef union(x,y):\n  px,py=find(x),find(y)\n  if px==py: return\n  if rank[px]<rank[py]: swap\n  parent[py]=px",
        },
    },
    {
        "id": "topological_sort",
        "metadata": {
            "name": "Topological Sort",
            "description": "Linear ordering of vertices in a DAG such that every edge goes from earlier to later.",
            "when_to_use": "Task scheduling, dependency resolution, course prerequisites, build systems.",
            "complexity": "O(V+E) time",
            "prerequisites": "directed acyclic graph (DAG)",
            "typical_signals": "dependency|prerequisite|ordering|DAG|build order|scheduling",
            "common_mistakes": "applying to cyclic graph|wrong indegree initialization|missing isolated nodes",
            "sample_pseudocode": "in-degree array, queue with all 0-indegree nodes\nwhile queue:\n  v=queue.pop()\n  order.append(v)\n  for u in adj[v]:\n    in[u]--\n    if in[u]==0: queue.append(u)",
        },
    },
    {
        "id": "greedy",
        "metadata": {
            "name": "Greedy Algorithm",
            "description": "Make locally optimal choices at each step, hoping to reach global optimum. Requires exchange argument proof.",
            "when_to_use": "Activity selection, fractional knapsack, Huffman coding, scheduling problems.",
            "complexity": "Usually O(N log N) with sorting",
            "prerequisites": "greedy choice property, optimal substructure",
            "typical_signals": "maximize|minimize|scheduling|interval|sort then greedily pick|exchange argument",
            "common_mistakes": "no proof of greedy correctness|wrong sorting criterion|ignoring ties",
            "sample_pseudocode": "sort by some criterion\nfor item in sorted_items:\n  if item fits current state:\n    take it, update state",
        },
    },
    {
        "id": "monotonic_stack",
        "metadata": {
            "name": "Monotonic Stack",
            "description": "Stack maintaining elements in monotonic order. Finds previous/next greater or smaller elements in O(N).",
            "when_to_use": "Next greater element, histogram max rectangle, stock span, daily temperatures.",
            "complexity": "O(N) time, O(N) space",
            "prerequisites": "array",
            "typical_signals": "next greater element|previous smaller|histogram|stock span|largest rectangle|monotone",
            "common_mistakes": "wrong stack direction (increasing vs decreasing)|processing order|off-by-one in answer",
            "sample_pseudocode": "stack=[]\nfor i in 0..N-1:\n  while stack and a[stack.top()]<a[i]:\n    j=stack.pop()\n    answer[j]=i # next greater\n  stack.push(i)",
        },
    },
    {
        "id": "heap_priority_queue",
        "metadata": {
            "name": "Heap / Priority Queue",
            "description": "Data structure supporting O(log N) insert and O(log N) extract-min/max. Used for greedy scheduling and Dijkstra.",
            "when_to_use": "K largest/smallest elements, Dijkstra, Prim's MST, median maintenance, scheduling.",
            "complexity": "O(log N) insert/extract, O(N) build",
            "prerequisites": "comparable elements",
            "typical_signals": "k-th largest|smallest sum|priority|always pick minimum|merge k lists|streaming median",
            "common_mistakes": "using max-heap when min-heap needed|not handling equal priorities|overflow in distance",
            "sample_pseudocode": "pq=min-heap\npush (priority, item)\nwhile pq:\n  p,item=heappop(pq)\n  process item",
        },
    },
    {
        "id": "backtracking",
        "metadata": {
            "name": "Backtracking",
            "description": "Systematically explore all possible candidates and abandon a branch as soon as it violates constraints.",
            "when_to_use": "Combinatorial search: N-Queens, Sudoku, permutations, subsets, constraint satisfaction.",
            "complexity": "Exponential in worst case, pruning reduces practical runtime",
            "prerequisites": "small input (N ≤ 20 typically)",
            "typical_signals": "all combinations|all permutations|sudoku|N-queens|generate all|constraint satisfaction",
            "common_mistakes": "no pruning leading to TLE|incorrect state restoration|missing base case",
            "sample_pseudocode": "def backtrack(state):\n  if complete(state): record; return\n  for choice in choices(state):\n    if valid(choice):\n      apply(choice)\n      backtrack(state)\n      undo(choice)",
        },
    },
    {
        "id": "bit_manipulation",
        "metadata": {
            "name": "Bit Manipulation",
            "description": "Use bitwise operations for compact state representation, bitmask DP, and arithmetic tricks.",
            "when_to_use": "N ≤ 20 states (bitmask DP), XOR tricks, set representation, fast power of 2 checks.",
            "complexity": "O(1) per operation; O(2^N * N) for bitmask DP",
            "prerequisites": "N ≤ 20 for bitmask DP",
            "typical_signals": "bitmask|XOR|subset sum|set cover|traveling salesman small|check bit|power of 2",
            "common_mistakes": "integer overflow for N>30|wrong bit ordering|not using long long for N>20",
            "sample_pseudocode": "check bit k: (mask>>k)&1\nset bit k: mask|(1<<k)\nclear bit k: mask&~(1<<k)\nxor trick: a^b^a = b",
        },
    },
    {
        "id": "graph_dp",
        "metadata": {
            "name": "Graph DP (DP on Trees/Graphs)",
            "description": "Dynamic programming where states are nodes in a graph or tree. Common in tree rerooting and DAG DP.",
            "when_to_use": "Tree diameter, maximum independent set on tree, DP on DAG, shortest path with states.",
            "complexity": "O(N) for tree DP typically",
            "prerequisites": "tree or DAG structure",
            "typical_signals": "tree|rerooting|subtree sum|DAG DP|tree diameter|number of paths in tree",
            "common_mistakes": "not handling rerooting correctly|mixing parent/child|incorrect DFS order",
            "sample_pseudocode": "def dfs(v, parent):\n  dp[v]=base\n  for u in adj[v]:\n    if u!=parent:\n      dfs(u,v)\n      dp[v]=combine(dp[v], dp[u])",
        },
    },
    {
        "id": "segment_tree",
        "metadata": {
            "name": "Segment Tree",
            "description": "Tree data structure for range queries and point/range updates in O(log N).",
            "when_to_use": "Range sum/min/max with updates. Point update range query. Range update with lazy propagation.",
            "complexity": "O(N) build, O(log N) query and update",
            "prerequisites": "array of N elements",
            "typical_signals": "range query with updates|online range min/max|lazy propagation|interval updates",
            "common_mistakes": "wrong merge operation|lazy propagation bugs|off-by-one in node indexing",
            "sample_pseudocode": "build(node,l,r)\nquery(node,l,r,ql,qr)\nupdate(node,l,r,pos,val)",
        },
    },
    {
        "id": "fibonacci_dp",
        "metadata": {
            "name": "Linear DP (Fibonacci-style)",
            "description": "Simple 1D DP where each state depends on a fixed number of previous states.",
            "when_to_use": "Fibonacci, climbing stairs, counting paths with fixed transitions.",
            "complexity": "O(N) time, O(1) space with rolling variables",
            "prerequisites": "sequence with recurrence relation",
            "typical_signals": "nth term|count ways|climb stairs|fibonacci|tile|recurrence",
            "common_mistakes": "wrong modular arithmetic|not using long long|incorrect base cases",
            "sample_pseudocode": "a,b=1,1\nfor i in 3..N:\n  a,b=b,a+b\nreturn b % MOD",
        },
    },
    {
        "id": "simulation",
        "metadata": {
            "name": "Simulation",
            "description": "Directly simulate the process described in the problem step by step. Follow the problem statement exactly.",
            "when_to_use": "When the problem describes a process or game and asks you to simulate rounds, steps, or states. Small constraints where brute force simulation is fast enough.",
            "complexity": "O(N * steps) — usually O(N) to O(N²)",
            "prerequisites": "understand the exact process described",
            "typical_signals": "simulate|game|rounds|turns|steps|process|until|while|repeat|each move|each round|what happens",
            "common_mistakes": "off-by-one in rounds|wrong termination condition|not resetting state between test cases",
            "sample_pseudocode": "state = initial\nwhile not done:\n  apply one step/round\n  check termination condition\nreturn result",
        },
    },
    {
        "id": "implementation",
        "metadata": {
            "name": "Implementation / Brute Force",
            "description": "Straightforward implementation of the problem statement. No advanced algorithm needed — just careful coding.",
            "when_to_use": "Easy problems (Codeforces 800-1200) where the answer follows directly from reading the input and applying simple operations. Small N where brute force is fine.",
            "complexity": "O(1) to O(N) — very fast",
            "prerequisites": "careful reading of constraints and output format",
            "typical_signals": "simple|straightforward|given a, b, c find|output yes/no|check if|small constraints|t test cases|single integer answer",
            "common_mistakes": "misreading output format|wrong data type (int vs long long)|not handling multiple test cases|ignoring edge cases like N=1",
            "sample_pseudocode": "t = read int\nfor each test case:\n  read inputs\n  compute answer directly\n  print answer",
        },
    },
    {
        "id": "math_formula",
        "metadata": {
            "name": "Math / Direct Formula",
            "description": "Derive a closed-form mathematical formula or use number theory to compute the answer directly.",
            "when_to_use": "When there is a pattern, formula, or mathematical insight that gives the answer in O(1) or O(log N). Game theory, GCD/LCM, modular arithmetic, parity arguments.",
            "complexity": "O(1) or O(log N)",
            "prerequisites": "mathematical insight or pattern recognition",
            "typical_signals": "divisible|modulo|parity|even odd|gcd|lcm|formula|pattern|mathematical|number of rounds|winner|always|never|optimal play",
            "common_mistakes": "integer overflow without long long|wrong modular arithmetic|not considering edge cases in formula|wrong parity analysis",
            "sample_pseudocode": "read a, b, c\nanswer = derive formula from a, b, c\nprint answer",
        },
    },
    {
        "id": "string_processing",
        "metadata": {
            "name": "String Processing",
            "description": "Process or transform strings character by character. Count characters, find patterns, check conditions.",
            "when_to_use": "Problems involving strings: counting characters, finding substrings, checking palindromes, rearranging characters.",
            "complexity": "O(N) or O(N²) for naive substring",
            "prerequisites": "string input",
            "typical_signals": "string|characters|substring|palindrome|rearrange|count letters|anagram|lexicographic|reverse",
            "common_mistakes": "wrong string indexing|not handling empty string|case sensitivity|wrong comparison",
            "sample_pseudocode": "s = read string\nfor c in s:\n  process character c\nreturn result",
        },
    },
]

PATTERNS = [
    {
        "id": "pattern_range_query",
        "metadata": {
            "name": "Pattern: Range Query",
            "description": "Problems asking for sum/min/max/count over subarrays, answered online or offline.",
            "when_to_use": "Multiple queries over subarrays or subranges.",
            "complexity": "O(N) to O(N log N) depending on structure",
            "prerequisites": "array",
            "typical_signals": "query l r|subarray sum|range minimum|online queries|offline queries",
            "common_mistakes": "choosing wrong data structure|not handling edge cases for empty range",
            "sample_pseudocode": "Use prefix sum for static, segment tree for dynamic",
        },
    },
    {
        "id": "pattern_counting",
        "metadata": {
            "name": "Pattern: Count Ways / Combinations",
            "description": "Count number of valid arrangements, paths, or selections.",
            "when_to_use": "How many ways to... problems. Often DP or combinatorics.",
            "complexity": "Varies widely",
            "prerequisites": "depends on subproblem",
            "typical_signals": "count the number|how many ways|arrangements|permutations|combinations modulo",
            "common_mistakes": "forgetting modular arithmetic|double counting|missing base case",
            "sample_pseudocode": "dp[i]=number of ways to reach state i\ndp[i]+=dp[j] for valid transitions j->i",
        },
    },
]


def seed():
    print("Seeding knowledge base...")
    all_docs = ALGORITHMS + PATTERNS
    for doc in all_docs:
        text = (
            f"Algorithm: {doc['metadata']['name']}\n"
            f"Description: {doc['metadata']['description']}\n"
            f"When to use: {doc['metadata']['when_to_use']}\n"
            f"Complexity: {doc['metadata']['complexity']}\n"
            f"Signals: {doc['metadata']['typical_signals']}\n"
            f"Pseudocode: {doc['metadata']['sample_pseudocode']}"
        )
        upsert_strategy(doc["id"], text, doc["metadata"])
        print(f"  [OK] {doc['metadata']['name']}")

    total = get_collection_count()
    print(f"\nKnowledge base seeded: {total} entries total.")


if __name__ == "__main__":
    seed()
