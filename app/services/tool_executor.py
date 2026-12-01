"""Tool execution service module."""

from typing import Any, Callable
import numpy as np

from app.tools.quadratic import solve_quadratic
from app.tools.eigenvalue import solve_eigenvalues
from app.tools.matrix import multiply_matrices

AVAILABLE_TOOLS: dict[str, Callable[..., Any]] = {
    "solve_quadratic": solve_quadratic,
    "solve_eigenvalues": solve_eigenvalues,
    "multiply_matrices": multiply_matrices,
}


def serialize_tool_result(data: Any) -> Any:
    """Convert tool results to JSON-compatible data structures.

    Args:
        data: Raw tool output data.

    Returns:
        JSON-serializable data structure.
    """
    if isinstance(data, complex):
        return f"{data.real:g} + {data.imag:g}j" if data.imag >= 0 else f"{data.real:g} - {-data.imag:g}j"
    if isinstance(data, (np.ndarray, list, tuple)):
        return [serialize_tool_result(item) for item in data]
    if isinstance(data, dict):
        return {key: serialize_tool_result(value) for key, value in data.items()}
    if isinstance(data, (np.floating, float)):
        return float(data)
    if isinstance(data, (np.integer, int)):
        return int(data)
    return data


def execute_tool(name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
    """Execute a registered mathematical tool by name with provided arguments.

    Args:
        name: Name of the tool function to call.
        arguments: Dictionary of keyword arguments for the function.

    Returns:
        Serialized dictionary of the tool's return value or error.

    Raises:
        ValueError: If the tool name is not recognized in AVAILABLE_TOOLS.
    """
    if name not in AVAILABLE_TOOLS:
        raise ValueError(
            f"Unknown tool '{name}'. Available tools: {list(AVAILABLE_TOOLS.keys())}"
        )

    tool_func = AVAILABLE_TOOLS[name]
    kwargs = arguments or {}

    try:
        raw_result = tool_func(**kwargs)
        return serialize_tool_result(raw_result)
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {str(exc)}"}
