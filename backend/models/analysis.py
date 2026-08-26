"""
models/analysis.py — Output of the Constraint Analyzer.
"""
from pydantic import BaseModel, Field
from typing import Optional


class ComplexityOption(BaseModel):
    notation: str          # e.g. "O(N log N)"
    feasible: bool
    reason: str


class ConstraintAnalysis(BaseModel):
    """Structured output produced by Module 1 — Constraint Analyzer."""
    problem_type: str = Field(default="", description="e.g. Graph, DP, String, Geometry")
    n_bound: Optional[int] = Field(None, description="Value of N (main constraint variable)")
    m_bound: Optional[int] = Field(None, description="Value of M if present")
    k_bound: Optional[int] = Field(None, description="Value of K if present")
    time_limit_seconds: Optional[float] = Field(None)
    memory_limit_mb: Optional[int] = Field(None)
    required_complexity: str = Field(default="", description="Recommended time complexity")
    feasible_complexities: list[ComplexityOption] = Field(default_factory=list)
    identified_topics: list[str] = Field(default_factory=list)
    variables: dict[str, str] = Field(default_factory=dict, description="Key variables and their meanings")
    edge_cases: list[str] = Field(default_factory=list)
    algorithmic_restrictions: list[str] = Field(default_factory=list)
    raw_summary: str = Field(default="", description="LLM-produced free-text summary")
