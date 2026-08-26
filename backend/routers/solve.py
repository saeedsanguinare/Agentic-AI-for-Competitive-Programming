"""
routers/solve.py — Main pipeline endpoint with SSE streaming.
Also exposes individual-stage endpoints for testing.
"""
import asyncio
import uuid
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional

from backend.services import pipeline_service
from backend.services.demo_problems import get_demo_problem, list_demo_problems
from backend.services.execution_service import compile_cpp, run_binary
from backend.config import settings

router = APIRouter()


class SolveRequest(BaseModel):
    statement: str
    demo_id: Optional[str] = None
    session_id: Optional[str] = None


class ExecuteRequest(BaseModel):
    source_code: str
    test_input: str = ""


@router.post("/solve")
async def solve(req: SolveRequest):
    """
    Main pipeline endpoint.
    Streams SSE events as the pipeline progresses.
    """
    session_id = req.session_id or str(uuid.uuid4())
    statement = req.statement

    # If demo_id provided, inject prebuilt test cases into the problem statement
    demo = None
    if req.demo_id:
        demo = get_demo_problem(req.demo_id)
        if demo:
            statement = demo["statement"]

    async def event_generator():
        async for event in pipeline_service.run_pipeline(statement, session_id):
            yield event

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@router.post("/execute")
async def execute_code(req: ExecuteRequest):
    """
    Execute arbitrary C++ code against provided stdin.
    Used for the 'Run Code' button in the frontend.
    """
    compilation = compile_cpp(req.source_code)
    if not compilation.success:
        return {
            "compilation_success": False,
            "compilation_error": compilation.stderr,
            "stdout": "",
            "stderr": "",
            "exit_code": compilation.return_code,
            "execution_time_ms": 0,
        }

    bin_path = getattr(compilation, "_bin_path", None)
    if not bin_path:
        return {"compilation_success": False, "compilation_error": "Binary path missing"}

    stdout, stderr, exit_code, elapsed = run_binary(bin_path, req.test_input)
    return {
        "compilation_success": True,
        "stdout": stdout,
        "stderr": stderr,
        "exit_code": exit_code,
        "execution_time_ms": round(elapsed, 2),
    }


@router.get("/demos")
async def list_demos():
    """Return the list of built-in demo problems."""
    return {"demos": list_demo_problems()}


@router.get("/demo/{demo_id}")
async def get_demo(demo_id: str):
    """Return a specific demo problem."""
    demo = get_demo_problem(demo_id)
    if not demo:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Demo '{demo_id}' not found")
    return demo
