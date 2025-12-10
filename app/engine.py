"""
Workflow Engine

The core execution engine that runs workflows.
"""

from typing import Dict, Any, List, Callable, Optional
from datetime import datetime
import uuid
from app.models import (
    WorkflowGraph, WorkflowState, ExecutionLogEntry, 
    RunResult, NodeConfig, EdgeConfig, LoopConfig
)
from app.tool_registry import ToolRegistry


class WorkflowEngine:
    """Executes workflow graphs."""
    
    def __init__(self, tool_registry: ToolRegistry):
        """Initialize the engine."""
        self.tool_registry = tool_registry
        self.node_functions: Dict[str, Callable] = {}
        self.graphs: Dict[str, WorkflowGraph] = {}
        self.runs: Dict[str, RunResult] = {}
    
    def register_node_function(self, node_name: str, func: Callable) -> None:
        """Register a function for a node."""
        self.node_functions[node_name] = func
        print(f"✓ Node function registered: {node_name}")
    
    def create_graph(self, graph: WorkflowGraph) -> str:
        """Save a workflow graph."""
        graph_id = f"graph_{uuid.uuid4().hex[:8]}"
        self.graphs[graph_id] = graph
        print(f"✓ Graph created: {graph_id} ({graph.name})")
        return graph_id
    
    def run(
        self,
        graph_id: str,
        initial_state: Dict[str, Any],
        tools_enabled: bool = True
    ) -> RunResult:
        """Execute a workflow."""
        # Validate graph exists
        if graph_id not in self.graphs:
            raise ValueError(f"Graph '{graph_id}' not found")
        
        graph = self.graphs[graph_id]
        run_id = f"run_{uuid.uuid4().hex[:8]}"
        
        # Initialize execution tracking
        state = initial_state.copy()
        execution_log: List[ExecutionLogEntry] = []
        step = 0
        
        try:
            # Start from the start_node
            current_node_name = graph.start_node
            
            # Execute until no more nodes
            while current_node_name:
                step += 1
                
                # Prevent infinite loops
                if step > 100:
                    raise RuntimeError("Maximum 100 steps exceeded. Possible infinite loop.")
                
                # Get node configuration
                node_config = self._get_node_config(graph, current_node_name)
                if not node_config:
                    break
                
                # Record state before execution
                state_before = state.copy()
                
                try:
                    # Execute the node
                    state = self._execute_node(
                        current_node_name,
                        node_config,
                        state,
                        tools_enabled
                    )
                    
                    # Log the step
                    log_entry = ExecutionLogEntry(
                        step=step,
                        node_name=current_node_name,
                        status="success",
                        state_before=state_before,
                        state_after=state.copy(),
                        error=None
                    )
                    execution_log.append(log_entry)
                    
                    print(f"✓ Step {step}: {current_node_name} executed")
                    
                except Exception as e:
                    # Log the error
                    log_entry = ExecutionLogEntry(
                        step=step,
                        node_name=current_node_name,
                        status="failed",
                        state_before=state_before,
                        state_after=state.copy(),
                        error=str(e)
                    )
                    execution_log.append(log_entry)
                    
                    print(f"✗ Step {step}: {current_node_name} failed - {e}")
                    raise
                
                # Determine next node
                current_node_name = self._get_next_node(graph, current_node_name, state)
            
            # Create successful result
            result = RunResult(
                run_id=run_id,
                graph_id=graph_id,
                final_state=state,
                execution_log=execution_log,
                status="completed",
                error=None
            )
            
        except Exception as e:
            # Create failed result
            result = RunResult(
                run_id=run_id,
                graph_id=graph_id,
                final_state=state,
                execution_log=execution_log,
                status="failed",
                error=str(e)
            )
        
        # Store the run result
        self.runs[run_id] = result
        return result
    
    def get_run_state(self, run_id: str) -> Dict[str, Any]:
        """Get the current state of a run."""
        if run_id not in self.runs:
            raise ValueError(f"Run '{run_id}' not found")
        
        return self.runs[run_id].final_state
    
    def _execute_node(
        self,
        node_name: str,
        node_config: NodeConfig,
        state: Dict[str, Any],
        tools_enabled: bool
    ) -> Dict[str, Any]:
        """Execute a single node."""
        if node_name not in self.node_functions:
            raise ValueError(f"No function registered for node '{node_name}'")
        
        node_func = self.node_functions[node_name]
        
        # Execute the node function
        if tools_enabled:
            updated_state = node_func(state, self.tool_registry)
        else:
            updated_state = node_func(state)
        
        return updated_state
    
    def _get_node_config(
        self,
        graph: WorkflowGraph,
        node_name: str
    ) -> Optional[NodeConfig]:
        """Get configuration for a node by name."""
        for node in graph.nodes:
            if node.name == node_name:
                return node
        return None
    
    def _get_next_node(
        self,
        graph: WorkflowGraph,
        current_node_name: str,
        state: Dict[str, Any]
    ) -> Optional[str]:
        """Determine which node should run next."""
        # Find edges starting from current node
        next_nodes = [
            edge.to_node for edge in graph.edges
            if edge.from_node == current_node_name
        ]
        
        # If no edges, we're done
        if not next_nodes:
            return None
        
        # If single edge, just return it
        if len(next_nodes) == 1:
            return next_nodes[0]
        
        # If multiple edges (branching), evaluate conditions
        for edge in graph.edges:
            if edge.from_node == current_node_name:
                if edge.condition:
                    try:
                        if self._evaluate_condition(edge.condition, state):
                            return edge.to_node
                    except Exception as e:
                        print(f"Warning: Error evaluating condition: {e}")
                else:
                    return edge.to_node
        
        # Default: return first next node
        return next_nodes[0] if next_nodes else None
    
    def _evaluate_condition(self, condition: str, state: Dict[str, Any]) -> bool:
        """Evaluate a conditional expression."""
        safe_dict = {"state": state}
        result = eval(condition, {"__builtins__": {}}, safe_dict)
        return bool(result)
