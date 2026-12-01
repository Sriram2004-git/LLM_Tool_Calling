"""End-to-end verification script for Gemini Function Calling with Pydantic MathResponse."""

import sys
from app.llm.gemini_client import process_query
from app.models.responses import MathResponse


def run_e2e_verification() -> bool:
    test_queries = [
        (
            "Quadratic Equation",
            "Solve the quadratic equation x^2 - 5x + 6 = 0",
            "solve_quadratic",
        ),
        (
            "Matrix Multiplication",
            "Multiply matrix [[1, 2], [3, 4]] by [[5, 6], [7, 8]]",
            "multiply_matrices",
        ),
        (
            "Eigenvalue & Eigenvector",
            "Find the eigenvalues and eigenvectors of matrix [[2, 0], [0, 3]]",
            "solve_eigenvalues",
        ),
    ]

    print("=================================================================")
    print("      LIVE GEMINI FUNCTION CALLING + PYDANTIC MATHRESPONSE       ")
    print("=================================================================")

    all_passed = True

    for name, query, expected_tool in test_queries:
        print(f"\n--- Testing: {name} ---")
        print(f"User Query: {query}")
        try:
            response = process_query(query)
            print("Received Structured Response:")
            print(f"  • equation_to_solve : {response.equation_to_solve}")
            print(f"  • arguments         : {response.arguments}")
            print(f"  • method_used       : {response.method_used}")
            print(f"  • solved_response   : {response.solved_response}")

            assert isinstance(response, MathResponse), "Response is not a MathResponse instance"
            assert response.equation_to_solve, "Missing equation_to_solve"
            assert response.method_used == expected_tool or expected_tool in response.method_used, (
                f"Unexpected method: {response.method_used} (expected {expected_tool})"
            )
            assert response.solved_response is not None, "Missing solved_response"
            print(f"Result: PASS ({name})")
        except Exception as exc:
            print(f"Result: FAIL with error: {type(exc).__name__}: {exc}")
            all_passed = False

    return all_passed


if __name__ == "__main__":
    success = run_e2e_verification()
    sys.exit(0 if success else 1)
