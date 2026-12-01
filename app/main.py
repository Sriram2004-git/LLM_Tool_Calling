"""CLI entry point for the LLM Tool Calling Math Assistant."""

import sys
from pathlib import Path

# Ensure project root is in sys.path for direct script execution
project_root = str(Path(__file__).resolve().parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from app.llm.gemini_client import process_query


def run_cli() -> None:
    """Run the interactive command-line interface loop."""
    print("==================================================")
    print("      LLM Tool Calling Math Assistant (Gemini)    ")
    print("==================================================")
    print("Enter a mathematical problem (quadratic equation,")
    print("matrix multiplication, or eigenvalue/eigenvector).")
    print("Type 'stop' or 'quit' to exit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("stop", "quit"):
            print("Goodbye!")
            break

        try:
            response = process_query(user_input)
            print("\nAssistant:")
            print(f"equation_to_solve: {response.equation_to_solve}")
            print(f"arguments:         {response.arguments}")
            print(f"method_used:       {response.method_used}")
            print(f"solved_response:   {response.solved_response}\n")
        except Exception as exc:
            print(f"\nAssistant: I could not process that request: {exc}\n")


def main() -> None:
    """Main application entry point."""
    run_cli()


if __name__ == "__main__":
    main()
