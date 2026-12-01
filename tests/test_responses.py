"""Unit tests for the MathResponse Pydantic model."""

import pytest
from pydantic import ValidationError
from app.models.responses import MathResponse


def test_valid_complete_response():
    """Test creation of a complete valid MathResponse instance."""
    response = MathResponse(
        equation_to_solve="x^2 - 5x + 6 = 0",
        arguments="a=1, b=-5, c=6",
        method_used="solve_quadratic",
        solved_response="2, 3",
    )
    assert response.equation_to_solve == "x^2 - 5x + 6 = 0"
    assert response.arguments == "a=1, b=-5, c=6"
    assert response.method_used == "solve_quadratic"
    assert response.solved_response == "2, 3"


def test_optional_arguments():
    """Test that arguments field is optional and defaults to None when omitted or set to None."""
    # Omitted arguments
    response_omitted = MathResponse(
        equation_to_solve="x^2 + 1 = 0",
        method_used="solve_quadratic",
        solved_response="+1j, -1j",
    )
    assert response_omitted.arguments is None

    # Explicitly None arguments
    response_none = MathResponse(
        equation_to_solve="x^2 + 1 = 0",
        arguments=None,
        method_used="solve_quadratic",
        solved_response="+1j, -1j",
    )
    assert response_none.arguments is None


def test_required_fields_validation():
    """Test that omitting required fields raises a ValidationError."""
    # Missing equation_to_solve
    with pytest.raises(ValidationError):
        MathResponse(
            method_used="solve_quadratic",
            solved_response="2, 3",
        )

    # Missing method_used
    with pytest.raises(ValidationError):
        MathResponse(
            equation_to_solve="x^2 - 5x + 6 = 0",
            solved_response="2, 3",
        )

    # Missing solved_response
    with pytest.raises(ValidationError):
        MathResponse(
            equation_to_solve="x^2 - 5x + 6 = 0",
            method_used="solve_quadratic",
        )


def test_structured_matrix_result():
    """Test that solved_response can represent structured matrix-like results."""
    matrix_result = [[19.0, 22.0], [43.0, 50.0]]
    response = MathResponse(
        equation_to_solve="Multiply [[1, 2], [3, 4]] and [[5, 6], [7, 8]]",
        arguments="matrix_a=[[1, 2], [3, 4]], matrix_b=[[5, 6], [7, 8]]",
        method_used="multiply_matrices",
        solved_response=matrix_result,
    )
    assert response.solved_response == matrix_result
