"""
models/strategy.py — Output of the Retrieval-Augmented Strategy Engine.
"""
from pydantic import BaseModel, Field


class RetrievedStrategy(BaseModel):
    """A single strategy retrieved from the knowledge base."""
    name: str
    description: str
    when_to_use: str
    complexity: str
    prerequisites: list[str] = Field(default_factory=list)
    typical_signals: list[str] = Field(default_factory=list)
    common_mistakes: list[str] = Field(default_factory=list)
    sample_pseudocode: str = ""
    similarity_score: float = 0.0


class StrategyRetrieval(BaseModel):
    """Complete output of Module 2 — Retrieval-Augmented Strategy Engine."""
    retrieved: list[RetrievedStrategy] = Field(default_factory=list)
    selected_strategy: str = Field(default="", description="Name of the chosen strategy")
    selection_rationale: str = Field(default="", description="Why this strategy was selected")
