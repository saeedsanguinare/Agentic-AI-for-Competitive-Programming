"""
models/problem.py — Input and core problem representation.
"""
from pydantic import BaseModel, Field
from typing import Optional


class ProblemInput(BaseModel):
    """Raw problem input from the user or demo."""
    statement: str = Field(..., description="The full natural-language problem statement")
    demo_id: Optional[str] = Field(None, description="If set, uses a built-in demo problem")
    session_id: Optional[str] = Field(None, description="Session ID for tracking (auto-generated if None)")


class SampleTestCase(BaseModel):
    """A single input/output pair from the problem statement."""
    input: str
    expected_output: str
    label: str = "Sample"
