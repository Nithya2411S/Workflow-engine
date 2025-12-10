"""
FastAPI Application

Exposes the workflow engine as REST APIs.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any

from app.models import (
    CreateGraphRequest, RunGraphRequest, GraphIdResponse,
    WorkflowGraph, RunResult
)
from app.engine import WorkflowEngine
from app.tool_registry import ToolRegistry
from app.workflows.code_review import (
    get_code_review_workflow_definition,
    register_code_review_nodes
)


# ============================================
# INITIALIZE APP & ENGINE
# ============================================

app = FastAPI(
    title="Workflow Engine API",
    description="A simplified LangGraph-like workflow execution engine",
    version="1.0.0"
)

# Create tool registry and engine
tool_registry = ToolRegistry()
engine = WorkflowEngine(tool_registry)

# Register the code review workflow nodes
register_code_review_nodes(engine)

print("\n" + "="*60)
print("🚀 Workflow Engine Started")
print("="*60)
print(f"✓ Tools available: {list(tool_registry.list_tools().keys())}")
print(f"✓ Nodes registered: 5 (code_review workflow)")
print("="*60 + "\n")


# ============================================
# API ENDPOINT 1: GET WORKFLOW DEFINITION
# ============================================

@app.get(
    "/workflows/code-review",
    response_model=Dict[str, Any],
    tags=["Workflows"],
    summary="Get Code Review Workflow Definition"
)
async def get_code_review_workflow():
    """Get the definition of the Code Review workflow."""
    return get_code_review_workflow_definition()


# ============================================
# API ENDPOINT 2: CREATE A WORKFLOW GRAPH
# ============================================

@app.post(
    "/graph/create",
    response_model=GraphIdResponse,
    tags=["Graphs"],
    summary="Create a New Workflow Graph"
)
async def create_graph(request: CreateGraphRequest) -> GraphIdResponse:
    """Create a new workflow graph definition."""
    try:
        graph = request.graph
        
        # Check that start_node exists
        node_names = [node.name for node in graph.nodes]
        if graph.start_node not in node_names:
            raise ValueError(f"start_node '{graph.start_node}' not found in nodes")
        
        # Check that all edges reference valid nodes
        for edge in graph.edges:
            if edge.from_node not in node_names:
                raise ValueError(f"Edge references non-existent node: {edge.from_node}")
            if edge.to_node not in node_names:
                raise ValueError(f"Edge references non-existent node: {edge.to_node}")
        
        # Create the graph
        graph_id = engine.create_graph(graph)
        
        return GraphIdResponse(
            graph_id=graph_id,
            message=f"Graph '{graph.name}' created successfully"
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================
# API ENDPOINT 3: RUN A WORKFLOW
# ============================================

@app.post(
    "/graph/run",
    response_model=RunResult,
    tags=["Execution"],
    summary="Execute a Workflow"
)
async def run_graph(request: RunGraphRequest) -> RunResult:
    """Execute a workflow with the given initial state."""
    try:
        result = engine.run(
            graph_id=request.graph_id,
            initial_state=request.initial_state
        )
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================
# API ENDPOINT 4: GET RUN STATE
# ============================================

@app.get(
    "/graph/state/{run_id}",
    response_model=Dict[str, Any],
    tags=["Execution"],
    summary="Get Current State of a Run"
)
async def get_run_state(run_id: str) -> Dict[str, Any]:
    """Get the current state of a workflow execution."""
    try:
        state = engine.get_run_state(run_id)
        return state
    
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


# ============================================
# ROOT ENDPOINT
# ============================================

@app.get(
    "/",
    tags=["Info"],
    summary="API Overview"
)
async def root():
    """Welcome to the Workflow Engine API!"""
    return {
        "message": "Welcome to Workflow Engine API",
        "docs": "/docs",
        "endpoints": {
            "workflow_definition": "GET /workflows/code-review",
            "create_graph": "POST /graph/create",
            "run_workflow": "POST /graph/run",
            "check_state": "GET /graph/state/{run_id}"
        }
    }


# ============================================
# ERROR HANDLERS
# ============================================

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle any unhandled exceptions."""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )
