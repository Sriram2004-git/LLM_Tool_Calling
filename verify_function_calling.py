"""Manual script to verify Gemini Function Calling for all three mathematical tools."""

import sys
from app.llm.gemini_client import process_query


def run_verification() -> bool:
    test_cases = [
        ("Quadratic", "Solve the quadratic equation x^2 - 5x + 6 = 0", "solve_quadratic"),
        ("Eigenvalue", "Find the eigenvalues and eigenvectors of matrix [[2, 0], [0, 3]]", "solve_eigenvalues"),
        ("Matrix Multiplication", "Multiply matrix [[1, 2], [3, 4]] by [[5, 6], [7, 8]]", "multiply_matrices"),
    ]

    all_passed = True

    for label, query, expected_tool in test_cases:
        print(f"\n--- Testing {label} Tool Calling ---")
        print(f"Query: {query}")
        try:
            res = process_query(query)
            print(f"Tool selected by Gemini: {res.method_used}")
            print(f"Arguments extracted: {res.arguments}")
            print(f"Tool execution result: {res.solved_response}")

            if res.method_used == expected_tool or expected_tool in res.method_used:
                print(f"Status: PASS ({label})")
            else:
                print(f"Status: FAIL - Expected {expected_tool}, got {res.method_used}")
                all_passed = False
        except Exception as exc:
            print(f"Status: FAIL with exception: {type(exc).__name__}: {exc}")
            all_passed = False

    return all_passed


if __name__ == "__main__":
    success = run_verification()
    sys.exit(0 if success else 1)
