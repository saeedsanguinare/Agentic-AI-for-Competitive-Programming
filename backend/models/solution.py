"""
models/solution.py — Output of the Reasoning & Planning Agent and Code Generation Agent.
"""
from pydantic import BaseModel, Field
from typing import Optional


class ReasoningPlan(BaseModel):
    """Structured reasoning plan produced by Module 3."""
    interpretation: str = ""
    key_observation: str = ""
    algorithm: str = ""
    why_algorithm_fits: str = ""
    state_definition: str = ""
    transition: str = ""
    data_structures: list[str] = Field(default_factory=list)
    pseudocode: str = ""
    time_complexity: str = ""
    space_complexity: str = ""
    edge_cases: list[str] = Field(default_factory=list)
    potential_pitfalls: list[str] = Field(default_factory=list)


class GeneratedCode(BaseModel):
    """Output of Module 4 — Implementation Agent."""
    source_code: str = ""
    language: str = "cpp17"
    implementation_notes: str = ""
    iteration: int = 1
