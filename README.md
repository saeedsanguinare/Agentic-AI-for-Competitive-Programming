# Agentic Competitive Programming Framework

> **Research Prototype** — An Agentic AI Framework for Automated Reasoning in Competitive Programming

A working prototype demonstrating how a **multi-stage agentic system** solves competitive programming problems differently from a conventional one-shot LLM like ChatGPT or Gemini.

---

## What Is This?

This framework demonstrates **orchestrated reasoning** through five independent agents that work in sequence with iterative feedback, rather than sending the entire problem to a single LLM call.

### The Core Pipeline

```
Problem Statement
      ↓
  Module 1: Constraint Analyzer
  (deterministic regex + LLM)
      ↓
  Module 2: RAG Strategy Engine
  (ChromaDB + sentence-transformers)
      ↓
  Module 3: Reasoning & Planning Agent
  (structured JSON plan, not raw CoT)
      ↓
  Module 4: Implementation Agent
  (C++17 code from structured plan)
      ↓
  Module 5: Validation & Critic Agent
  (real g++ execution + test runner)
      ↓
   PASS? ─── YES ──→ Final Solution
     │
     NO
     ↓
  Critic Diagnosis
     ↓
  Revision Loop (back to Module 3)
  (up to MAX_ITERATIONS=3)
```

### Why Is This Different From One-Shot LLM?

| | One-Shot LLM | This Framework |
|---|---|---|
| Reasoning stages | 1 | 5 |
| Constraint analysis | None | Deterministic + LLM |
| Strategy retrieval | None | Semantic RAG (ChromaDB) |
| Validation | None | Real g++ execution |
| Execution feedback | None | stdout/stderr/exit code |
| Iterative refinement | None | Up to 3 iterations |
| Structured plan | Not exposed | Exposed as JSON |
| Observability | Black box | Full audit trail |

---

## Architecture

```
prototype/
├── backend/
│   ├── main.py                    # FastAPI entrypoint
│   ├── config.py                  # Environment-configurable settings
│   ├── agents/
│   │   ├── constraint_agent.py    # Module 1: Constraint Analyzer
│   │   ├── retrieval_agent.py     # Module 2: RAG Strategy Engine
│   │   ├── reasoning_agent.py     # Module 3: Reasoning & Planning
│   │   ├── implementation_agent.py # Module 4: Code Generation
│   │   └── critic_agent.py        # Module 5: Validation & Critic
│   ├── services/
│   │   ├── llm_service.py         # LLM abstraction (swap providers via .env)
│   │   ├── retrieval_service.py   # ChromaDB + sentence-transformers
│   │   ├── execution_service.py   # g++ compilation sandbox
│   │   ├── demo_problems.py       # 4 built-in demo problems
│   │   └── pipeline_service.py    # Central orchestrator + SSE streaming
│   ├── models/                    # Pydantic shared state (ProblemState)
│   └── tests/                     # Unit tests
├── frontend/
│   └── src/
│       ├── App.tsx
│       ├── pages/
│       │   ├── MainPage.tsx        # Primary solver UI
│       │   └── ComparisonPage.tsx  # Architectural comparison
│       ├── components/
│       │   ├── PipelineVisualizer.tsx
│       │   ├── ConstraintPanel.tsx
│       │   ├── StrategyPanel.tsx
│       │   ├── ReasoningPanel.tsx
│       │   ├── CodePanel.tsx
│       │   └── ValidationPanel.tsx
│       ├── hooks/usePipeline.ts   # SSE pipeline state management
│       ├── services/api.ts        # API + SSE client
│       └── types/pipeline.ts      # TypeScript type definitions
├── scripts/
│   └── seed_knowledge_base.py     # Populate ChromaDB (run once)
├── data/chroma_db/                # Persisted vector database
├── requirements.txt
├── .env.example
└── README.md
```

---

## Five Agents / Modules

### Module 1 — Constraint Analyzer

**File:** `backend/agents/constraint_agent.py`

Combines two approaches:
- **Deterministic parsing**: Regex extracts N/M/K bounds, time limit, memory limit
- **LLM analysis**: Identifies problem type, topics, edge cases, sample tests

**Key output:**
```json
{
  "problem_type": "Graph",
  "n_bound": 200000,
  "required_complexity": "O(N log N)",
  "feasible_complexities": [
    {"notation": "O(N log N)", "feasible": true},
    {"notation": "O(N²)", "feasible": false, "reason": "N²=40bn ops — TLE"}
  ],
  "identified_topics": ["BFS", "Shortest Path"]
}
```

### Module 2 — Retrieval-Augmented Strategy Engine

**File:** `backend/agents/retrieval_agent.py`

- Queries ChromaDB with semantic similarity using `all-MiniLM-L6-v2` embeddings
- Knowledge base: 23 algorithm strategies + patterns (seeded locally)
- Returns top-5 strategies with cosine similarity scores
- LLM selects the best strategy given the constraints

### Module 3 — Reasoning & Planning Agent

**File:** `backend/agents/reasoning_agent.py`

Produces a structured JSON plan (NOT raw chain-of-thought):
```json
{
  "interpretation": "...",
  "key_observation": "...",
  "algorithm": "BFS",
  "state_definition": "dist[v] = shortest distance from source",
  "transition": "dist[u] = dist[v] + 1 for all unvisited neighbors",
  "pseudocode": "...",
  "time_complexity": "O(V+E)",
  "potential_pitfalls": ["forgetting visited array"]
}
```

On revision iterations, incorporates structured critic feedback.

### Module 4 — Implementation Agent

**File:** `backend/agents/implementation_agent.py`

Generates C++17 code **strictly from the structured plan**. Does NOT re-analyze the problem independently. Receives: parsed problem + constraint analysis + selected strategy + reasoning plan.

### Module 5 — Validation & Critic Agent

**File:** `backend/agents/critic_agent.py`

- **A. Sample Tests**: Runs all extracted test cases through g++
- **B. Edge Cases**: Generates min/max/boundary test cases
- **C. Complexity Check**: Detects O(N²) when O(N log N) required
- **D. Code Review**: LLM identifies root cause of failures

Returns structured feedback that drives the next iteration.

---

## Data Flow (ProblemState)

All agents read from and write to a central `ProblemState` Pydantic model:

```python
class ProblemState(BaseModel):
    session_id: str
    problem_statement: str
    constraint_analysis: Optional[ConstraintAnalysis]
    strategy_retrieval: Optional[StrategyRetrieval]
    reasoning_plan: Optional[ReasoningPlan]
    generated_code: Optional[GeneratedCode]
    validation_result: Optional[ValidationResult]
    iteration_number: int
    iteration_history: list[IterationRecord]
    final_status: Literal["pending", "running", "pass", "fail", "error"]
    pipeline_log: list[str]
```

---

## RAG Knowledge Base

**Location:** `data/chroma_db/`  
**Seeding script:** `scripts/seed_knowledge_base.py`

Contains 23 entries covering:

| Algorithms | Patterns |
|-----------|---------|
| Binary Search | Range Query |
| BFS / DFS | Count Ways |
| Dijkstra | |
| Topological Sort | |
| DSU / Union-Find | |
| Sliding Window | |
| Two Pointers | |
| Prefix Sum | |
| DP (General) | |
| 0/1 Knapsack | |
| Unbounded Knapsack | |
| LCS | |
| Greedy | |
| Monotonic Stack | |
| Heap / Priority Queue | |
| Backtracking | |
| Bit Manipulation | |
| Graph DP | |
| Segment Tree | |
| Linear DP | |

---

## Execution Sandbox

**File:** `backend/services/execution_service.py`

```
Source Code → g++ compile → Binary → Execute with stdin
     ↓              ↓           ↓            ↓
 Temp .cpp    Capture stderr  Timeout    Capture stdout
                               10s       Compare vs expected
```

- Temp files written to system temp dir (avoids Unicode path issues on Windows)
- Hard timeout: `EXECUTION_TIMEOUT` seconds (default 10)
- Captures: stdout, stderr, exit code, elapsed time
- FastAPI server never crashes on execution failure

---

## Validation Loop

```
Validation fails
      ↓
Critic diagnoses root cause (LLM)
      ↓
feedback = ["wrong DP transition", "integer overflow"]
      ↓
Reasoning Agent (revision) receives feedback
      ↓
Generates revised plan
      ↓
Implementation Agent generates new code
      ↓
Validation reruns
```

Maximum iterations: `MAX_ITERATIONS` (default 3)

---

## Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- g++ (any modern version)

### Backend Setup

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Copy and configure .env
cp .env.example .env
# Edit .env: set LLM_API_KEY, LLM_MODEL

# 3. Seed the knowledge base (run once)
python -m scripts.seed_knowledge_base

# 4. Start the backend
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `openai` | `openai`, `google`, `anthropic` |
| `LLM_API_KEY` | _(required)_ | API key for the LLM provider |
| `LLM_MODEL` | `gpt-4o-mini` | Model name |
| `LLM_BASE_URL` | _(none)_ | Custom endpoint for OpenAI-compatible APIs |
| `LLM_TEMPERATURE` | `0.2` | Generation temperature |
| `MAX_ITERATIONS` | `3` | Maximum critic/revision loops |
| `EXECUTION_TIMEOUT` | `10` | C++ execution timeout (seconds) |
| `GPP_PATH` | `g++` | Path to g++ compiler |
| `CHROMA_PERSIST_DIR` | `./data/chroma_db` | ChromaDB storage path |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence-transformers model |
| `RETRIEVAL_TOP_K` | `5` | Number of strategies to retrieve |

---

## Running the Demo

1. Start the backend (see above)
2. Start the frontend
3. Click **"Demo Problems"** in the left panel
4. Select a problem (DP, Graph, Binary Search, or Knapsack)
5. Click **"Analyze & Solve"**
6. Watch the pipeline execute in real time

---

## Running Tests

```bash
# Constraint agent unit tests
python -m pytest backend/tests/test_constraint_agent.py -v

# Execution sandbox tests
python -m pytest backend/tests/test_execution_service.py -v
```

---

## Adding New Algorithm Strategies

Edit `scripts/seed_knowledge_base.py` and add an entry to `ALGORITHMS`:

```python
{
    "id": "my_algorithm",
    "metadata": {
        "name": "My Algorithm",
        "description": "...",
        "when_to_use": "...",
        "complexity": "O(N log N)",
        "prerequisites": "...",
        "typical_signals": "signal1|signal2|signal3",
        "common_mistakes": "mistake1|mistake2",
        "sample_pseudocode": "...",
    }
}
```

Then re-run `python -m scripts.seed_knowledge_base`.

---

## Switching LLM Providers

The system uses an abstraction layer in `backend/services/llm_service.py`.

To use a different provider, change `.env`:

```bash
# Google Gemini
LLM_PROVIDER=google
LLM_API_KEY=your-gemini-key
LLM_MODEL=gemini-1.5-flash

# Anthropic Claude
LLM_PROVIDER=anthropic
LLM_API_KEY=your-anthropic-key
LLM_MODEL=claude-3-haiku-20240307

# Local (OpenAI-compatible, e.g. Ollama)
LLM_PROVIDER=openai
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=no-key
LLM_MODEL=qwen2.5-coder
```

---

## Known Limitations

1. **LLM key required**: The system needs an LLM API key. Without one, only the deterministic constraint extraction runs.
2. **Windows g++ path**: If g++ path contains non-ASCII characters, set `SANDBOX_TEMP_DIR` to a path like `C:/temp/agentcp`.
3. **Cold start**: First run downloads `all-MiniLM-L6-v2` sentence-transformers model (~90MB).
4. **No parallel execution**: The pipeline runs sequentially (by design — agents depend on each other's output).
5. **C++ only**: Code generation targets C++17. Extending to Python/Java requires modifying the implementation agent.

---

## Future Improvements

1. **Better code execution**: Docker sandbox for true isolation
2. **More languages**: Python, Java support
3. **Larger knowledge base**: Import Codeforces editorial archive
4. **Formal benchmarking**: Systematic evaluation on CF/LeetCode problem sets
5. **Parallel agents**: Run multiple code generation strategies in parallel
6. **Memory across sessions**: Learn from past problem-solving sessions
7. **Interactive refinement**: Let user provide hints to the reasoning agent

---

## Research Integrity

This prototype demonstrates **architectural differences** between one-shot LLM usage and agentic orchestration. No performance benchmarks are fabricated. The comparison page is clearly labeled "Architectural Comparison" — not a claim of superiority without experimental evidence.

Terminology used throughout:
- *Orchestration* — coordination of multiple specialized agents
- *Structured reasoning* — plan as JSON, not free-form text
- *Retrieval-augmented strategy* — semantic edknowledge base lookup
- *Constraint-aware planning* — complexity inference before algorithm selection
- *Iterative refinement* — critic-driven revision loop
- *Execution feedback* — actual compiler/runtime output, not simulated

---
