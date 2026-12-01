"""Unit tests for the tool executor service."""

import pytest
from app.services.tool_executor import execute_tool, AVAILABLE_TOOLS


def test_quadratic_dispatch():
    """Test dispatching to solve_quadratic."""
    result = execute_tool("solve_quadratic", {"a": 1.0, "b": -5.0, "c": 6.0})
    assert result["root_type"] == "two_distinct_real_roots"
    assert sorted(result["roots"]) == [2.0, 3.0]


def test_eigenvalue_dispatch():
    """Test dispatching to solve_eigenvalues."""
    result = execute_tool("solve_eigenvalues", {"matrix": [[2.0, 0.0], [0.0, 3.0]]})
    assert sorted(result["eigenvalues"]) == [2.0, 3.0]


def test_matrix_dispatch():
    """Test dispatching to multiply_matrices."""
    result = execute_tool(
        "multiply_matrices",
        {
            "matrix_a": [[1.0, 2.0], [3.0, 4.0]],
            "matrix_b": [[5.0, 6.0], [7.0, 8.0]],
        },
    )
    assert result["result"] == [[19.0, 22.0], [43.0, 50.0]]
    assert result["shape"] == [2, 2]


def test_unknown_function_error():
    """Test that requesting an unknown tool raises ValueError."""
    with pytest.raises(ValueError, match="Unknown tool 'non_existent_tool'"):
        execute_tool("non_existent_tool", {})


def test_tool_error_handling():
    """Test that invalid tool arguments return an error dictionary rather than crashing."""
    result = execute_tool("solve_quadratic", {"a": 0, "b": 2, "c": 3})
    assert "error" in result
    assert "cannot be zero" in result["error"]
