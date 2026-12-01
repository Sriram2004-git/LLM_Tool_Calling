"""Unit tests for the CLI interface and structured output handling."""

from unittest.mock import patch
from app.main import run_cli
from app.models.responses import MathResponse


def test_structured_response_parsing():
    """Verify JSON/dict structured data parsing into MathResponse."""
    data = {
        "equation_to_solve": "x^2 - 5x + 6 = 0",
        "arguments": "a=1, b=-5, c=6",
        "method_used": "solve_quadratic",
        "solved_response": [2.0, 3.0],
    }
    response = MathResponse.model_validate(data)
    assert response.equation_to_solve == "x^2 - 5x + 6 = 0"
    assert response.arguments == "a=1, b=-5, c=6"
    assert response.method_used == "solve_quadratic"
    assert response.solved_response == [2.0, 3.0]


def test_required_fields_present():
    """Verify all four required fields are present in MathResponse."""
    response = MathResponse(
        equation_to_solve="test equation",
        arguments=None,
        method_used="solve_eigenvalues",
        solved_response=[1.0, 2.0],
    )
    assert hasattr(response, "equation_to_solve")
    assert hasattr(response, "arguments")
    assert hasattr(response, "method_used")
    assert hasattr(response, "solved_response")


@patch("builtins.input", side_effect=["quit"])
@patch("builtins.print")
def test_cli_exit_quit(mock_print, mock_input):
    """Test that entering 'quit' cleanly terminates the CLI."""
    run_cli()
    mock_print.assert_any_call("Goodbye!")


@patch("builtins.input", side_effect=["  STOP  "])
@patch("builtins.print")
def test_cli_exit_stop_case_insensitive(mock_print, mock_input):
    """Test that '  STOP  ' with whitespace and uppercase cleanly terminates the CLI."""
    run_cli()
    mock_print.assert_any_call("Goodbye!")


@patch("builtins.input", side_effect=["Solve x^2 - 5x + 6 = 0", "quit"])
@patch("app.main.process_query")
@patch("builtins.print")
def test_cli_continues_after_successful_query(mock_print, mock_process_query, mock_input):
    """Test that CLI processes a query, prints structured fields, and continues until quit."""
    mock_process_query.return_value = MathResponse(
        equation_to_solve="Solve x^2 - 5x + 6 = 0",
        arguments="a=1, b=-5, c=6",
        method_used="solve_quadratic",
        solved_response=[2.0, 3.0],
    )

    run_cli()

    mock_process_query.assert_called_once_with("Solve x^2 - 5x + 6 = 0")
    mock_print.assert_any_call("equation_to_solve: Solve x^2 - 5x + 6 = 0")
    mock_print.assert_any_call("arguments:         a=1, b=-5, c=6")
    mock_print.assert_any_call("method_used:       solve_quadratic")
    mock_print.assert_any_call("solved_response:   [2.0, 3.0]\n")
    mock_print.assert_any_call("Goodbye!")


@patch("builtins.input", side_effect=["invalid query", "stop"])
@patch("app.main.process_query", side_effect=ValueError("Invalid matrix dimensions"))
@patch("builtins.print")
def test_cli_handles_application_error(mock_print, mock_process_query, mock_input):
    """Test that CLI catches exceptions, displays an informative error message, and continues."""
    run_cli()

    mock_process_query.assert_called_once_with("invalid query")
    mock_print.assert_any_call("\nAssistant: I could not process that request: Invalid matrix dimensions\n")
    mock_print.assert_any_call("Goodbye!")
