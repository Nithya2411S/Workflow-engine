from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List

# ============================================
# 1. NODE DEFINITION
# ============================================
class NodeConfig(BaseModel):
    """Configuration for a single node in the workflow."""
    name: str = Field(..., description="Unique name of the node")
    node_type: str = Field(default="normal", description="Type: 'normal', 'branching', or 'loop'")


# ============================================
# 2. EDGE DEFINITION
# ============================================
class EdgeConfig(BaseModel):
    """Configuration for an edge (connection between nodes)."""
    from_node: str = Field(..., description="Source node name")
    to_node: str = Field(..., description="Destination node name")
    condition: Optional[str] = Field(None, description="Condition for branching (Python code)")


# ============================================
# 3. LOOP DEFINITION
# ============================================
class LoopConfig(BaseModel):
    """Configuration for a loop in the workflow."""
    node_name: str = Field(..., description="Node to loop")
    condition: str = Field(..., description="Loop condition (Python expression)")
    max_iterations: int = Field(default=10, description="Maximum iterations to prevent infinite loops")


# ============================================
# 4. WORKFLOW GRAPH DEFINITION
# ============================================
class WorkflowGraph(BaseModel):
    """Complete workflow definition."""
    name: str = Field(..., description="Workflow name")
    description: Optional[str] = Field(None, description="What this workflow does")
    nodes: List[NodeConfig] = Field(..., description="List of all nodes")
    edges: List[EdgeConfig] = Field(..., description="List of connections between nodes")
    loops: Optional[List[LoopConfig]] = Field(default=[], description="Loops in the workflow")
    start_node: str = Field(..., description="Name of the starting node")


# ============================================
# 5. STATE DEFINITION
# ============================================
class WorkflowState(BaseModel):
    """The state that flows through the workflow."""
    data: Dict[str, Any] = Field(default_factory=dict, description="The actual state data")


# ============================================
# 6. EXECUTION LOG ENTRY
# ============================================
class ExecutionLogEntry(BaseModel):
    """A single entry in the execution log."""
    step: int = Field(..., description="Step number")
    node_name: str = Field(..., description="Which node executed")
    status: str = Field(..., description="'success', 'failed', or 'skipped'")
    state_before: Dict[str, Any] = Field(..., description="State before this node ran")
    state_after: Dict[str, Any] = Field(..., description="State after this node ran")
    error: Optional[str] = Field(None, description="Error message if it failed")


# ============================================
# 7. RUN RESULT
# ============================================
class RunResult(BaseModel):
    """Result of executing a workflow."""
    run_id: str = Field(..., description="Unique run identifier")
    graph_id: str = Field(..., description="Which workflow was executed")
    final_state: Dict[str, Any] = Field(..., description="Final state after execution")
    execution_log: List[ExecutionLogEntry] = Field(..., description="Log of all steps")
    status: str = Field(..., description="'completed', 'failed', or 'running'")
    error: Optional[str] = Field(None, description="Error message if execution failed")


# ============================================
# 8. API REQUEST/RESPONSE MODELS
# ============================================
class CreateGraphRequest(BaseModel):
    """Request to create a new workflow graph."""
    graph: WorkflowGraph


class RunGraphRequest(BaseModel):
    """Request to execute a workflow."""
    graph_id: str = Field(..., description="Graph ID to execute")
    initial_state: Dict[str, Any] = Field(..., description="Starting state data")


class GraphIdResponse(BaseModel):
    """Response when a graph is created."""
    graph_id: str
    message: str
