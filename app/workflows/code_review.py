"""
Code Review Workflow

A concrete example workflow that reviews Python code quality.

Steps:
1. Extract functions from code
2. Analyze complexity
3. Detect issues/code smells
4. Generate suggestions
5. Calculate final quality score
"""

from typing import Dict, Any
from app.tool_registry import ToolRegistry


# ============================================
# NODE 1: EXTRACT FUNCTIONS
# ============================================

def extract_functions_node(state: Dict[str, Any], tools: ToolRegistry) -> Dict[str, Any]:
    """Extract all functions from the provided code."""
    
    code = state.get("code", "")
    
    if not code:
        raise ValueError("No code provided in state['code']")
    
    tool = tools.get("count_functions")
    result = tool(code)
    
    state["functions"] = result["functions"]
    state["function_count"] = result["count"]
    
    print(f"  → Extracted {result['count']} functions: {result['functions']}")
    
    return state


# ============================================
# NODE 2: ANALYZE COMPLEXITY
# ============================================

def analyze_complexity_node(state: Dict[str, Any], tools: ToolRegistry) -> Dict[str, Any]:
    """Analyze the complexity of the code."""
    
    code = state.get("code", "")
    
    tool = tools.get("calculate_complexity")
    result = tool(code)
    
    state["complexity_score"] = result["complexity_score"]
    state["complexity_level"] = result["level"]
    state["complexity_details"] = result["details"]
    
    print(f"  → Complexity score: {result['complexity_score']}/10 ({result['level']})")
    
    return state


# ============================================
# NODE 3: DETECT CODE SMELLS
# ============================================

def detect_issues_node(state: Dict[str, Any], tools: ToolRegistry) -> Dict[str, Any]:
    """Detect code quality issues."""
    
    code = state.get("code", "")
    
    tool = tools.get("detect_code_smells")
    result = tool(code)
    
    state["issues"] = result["issues"]
    state["issue_count"] = result["issues_count"]
    
    print(f"  → Detected {result['issues_count']} issue(s)")
    
    return state


# ============================================
# NODE 4: GENERATE SUGGESTIONS
# ============================================

def generate_suggestions_node(state: Dict[str, Any], tools: ToolRegistry) -> Dict[str, Any]:
    """Generate improvement suggestions based on quality score."""
    
    complexity = state.get("complexity_score", 5)
    issues = state.get("issue_count", 0)
    
    quality_score = max(1, min(10, 10 - complexity + (10 - issues)))
    state["quality_score"] = quality_score
    
    tool = tools.get("generate_suggestions")
    result = tool(quality_score)
    
    state["suggestions"] = result["suggestions"]
    state["next_steps"] = result["next_steps"]
    
    print(f"  → Quality score: {quality_score}/10")
    print(f"  → Suggestions: {len(result['suggestions'])} improvement(s)")
    
    return state


# ============================================
# NODE 5: GENERATE REPORT
# ============================================

def generate_report_node(state: Dict[str, Any], tools: ToolRegistry = None) -> Dict[str, Any]:
    """Generate a final code review report."""
    
    report = {
        "summary": "Code Review Report",
        "metrics": {
            "functions": state.get("function_count", 0),
            "complexity": state.get("complexity_score", 0),
            "issues": state.get("issue_count", 0),
            "quality": state.get("quality_score", 0)
        },
        "quality_assessment": _get_quality_assessment(state.get("quality_score", 0)),
        "recommendations": state.get("suggestions", []),
        "next_action": state.get("next_steps", "")
    }
    
    state["report"] = report
    state["review_complete"] = True
    
    print(f"  → Review complete! Quality: {state.get('quality_score')}/10")
    
    return state


# ============================================
# HELPER FUNCTION
# ============================================

def _get_quality_assessment(score: int) -> str:
    """Determine quality assessment based on score."""
    if score >= 8:
        return "Excellent ⭐⭐⭐"
    elif score >= 6:
        return "Good ⭐⭐"
    elif score >= 4:
        return "Fair ⭐"
    else:
        return "Needs Improvement"


# ============================================
# WORKFLOW SETUP
# ============================================

def get_code_review_workflow_definition() -> Dict[str, Any]:
    """Returns the workflow definition for code review."""
    
    return {
        "name": "code_review",
        "description": "Review Python code quality",
        "nodes": [
            {"name": "extract_functions", "node_type": "normal"},
            {"name": "analyze_complexity", "node_type": "normal"},
            {"name": "detect_issues", "node_type": "normal"},
            {"name": "generate_suggestions", "node_type": "normal"},
            {"name": "generate_report", "node_type": "normal"}
        ],
        "edges": [
            {"from_node": "extract_functions", "to_node": "analyze_complexity"},
            {"from_node": "analyze_complexity", "to_node": "detect_issues"},
            {"from_node": "detect_issues", "to_node": "generate_suggestions"},
            {"from_node": "generate_suggestions", "to_node": "generate_report"}
        ],
        "start_node": "extract_functions"
    }


def register_code_review_nodes(engine) -> None:
    """Register all node functions with the engine."""
    
    engine.register_node_function("extract_functions", extract_functions_node)
    engine.register_node_function("analyze_complexity", analyze_complexity_node)
    engine.register_node_function("detect_issues", detect_issues_node)
    engine.register_node_function("generate_suggestions", generate_suggestions_node)
    engine.register_node_function("generate_report", generate_report_node)
