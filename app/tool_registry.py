"""
Tool Registry

A collection of reusable functions ("tools") that nodes can call.
"""

from typing import Callable, Dict, Any
import re


class ToolRegistry:
    """Manages a collection of reusable tools (Python functions)."""
    
    def __init__(self):
        """Initialize the tool registry."""
        self.tools: Dict[str, Callable] = {}
        self._register_default_tools()
    
    def register(self, name: str, func: Callable) -> None:
        """Register a new tool."""
        if name in self.tools:
            raise ValueError(f"Tool '{name}' is already registered")
        self.tools[name] = func
        print(f"✓ Tool registered: {name}")
    
    def get(self, name: str) -> Callable:
        """Get a tool by name."""
        if name not in self.tools:
            raise KeyError(f"Tool '{name}' not found. Available tools: {list(self.tools.keys())}")
        return self.tools[name]
    
    def list_tools(self) -> Dict[str, str]:
        """List all available tools with their descriptions."""
        return {
            name: func.__doc__ or "No description"
            for name, func in self.tools.items()
        }
    
    def _register_default_tools(self) -> None:
        """Register built-in tools."""
        self.tools["count_functions"] = count_functions
        self.tools["calculate_complexity"] = calculate_complexity
        self.tools["detect_code_smells"] = detect_code_smells
        self.tools["generate_suggestions"] = generate_suggestions


# ============================================
# BUILT-IN TOOLS FOR CODE REVIEW WORKFLOW
# ============================================

def count_functions(code: str) -> Dict[str, Any]:
    """Count the number of functions in Python code."""
    pattern = r'def\s+(\w+)\s*\('
    functions = re.findall(pattern, code)
    
    return {
        "count": len(functions),
        "functions": functions,
        "message": f"Found {len(functions)} function(s)"
    }


def calculate_complexity(code: str) -> Dict[str, Any]:
    """Calculate code complexity using simple heuristics."""
    lines = len(code.split('\n'))
    
    max_indent = 0
    for line in code.split('\n'):
        indent = len(line) - len(line.lstrip())
        max_indent = max(max_indent, indent)
    
    conditions = len(re.findall(r'\bif\b|\belse\b|\belif\b', code))
    loops = len(re.findall(r'\bfor\b|\bwhile\b', code))
    
    complexity_score = min(10, 1 + (lines // 20) + (max_indent // 4) + conditions + loops)
    
    level = "Low" if complexity_score <= 3 else ("Medium" if complexity_score <= 7 else "High")
    
    return {
        "complexity_score": complexity_score,
        "level": level,
        "details": {
            "lines": lines,
            "max_indent": max_indent,
            "conditions": conditions,
            "loops": loops
        }
    }


def detect_code_smells(code: str) -> Dict[str, Any]:
    """Detect simple code quality issues."""
    issues = []
    
    for i, line in enumerate(code.split('\n'), 1):
        if len(line) > 100:
            issues.append(f"Line {i}: Very long line ({len(line)} chars)")
    
    assignments = re.findall(r'(\b[a-z]\b)\s*=', code)
    if assignments:
        issues.append(f"Poor variable naming: {', '.join(set(assignments))}")
    
    if '"""' not in code and "'''" not in code:
        functions = re.findall(r'def\s+(\w+)\s*\([^)]*\):', code)
        if functions:
            issues.append(f"Missing docstrings in functions: {', '.join(functions)}")
    
    return {
        "issues_count": len(issues),
        "issues": issues,
        "message": f"Found {len(issues)} potential issue(s)"
    }


def generate_suggestions(quality_score: int) -> Dict[str, Any]:
    """Generate improvement suggestions based on quality score."""
    if quality_score <= 3:
        suggestions = [
            "Add comprehensive docstrings",
            "Break functions into smaller pieces",
            "Reduce cyclomatic complexity",
            "Add type hints",
            "Write unit tests"
        ]
    elif quality_score <= 6:
        suggestions = [
            "Improve code documentation",
            "Add more edge case handling",
            "Consider refactoring long functions",
            "Add logging for debugging"
        ]
    else:
        suggestions = [
            "Add comprehensive test coverage",
            "Consider performance optimizations",
            "Add usage examples in docstrings"
        ]
    
    return {
        "quality_score": quality_score,
        "suggestions": suggestions,
        "next_steps": "Address the suggestions to improve code quality"
    }
