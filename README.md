# LLM Tool Calling Application

## Project Purpose

An LLM-powered CLI application demonstrating Google Gemini direct function calling and Pydantic structured output (`MathResponse`) for solving mathematical problems with Python-native calculation tools.

The application intentionally enforces direct tool execution (automatic SDK execution disabled) to showcase explicit tool orchestration, argument serialization, and structured schema validation.

## Architecture

```text
User CLI Input
      ↓
Gemini LLM
      ↓
Gemini Function Calling (name + arguments)
      ↓
tool_executor.py
      ├── solve_quadratic()
      ├── solve_eigenvalues()
      └── multiply_matrices()
      ↓
Mathematical Tool Result
      ↓
Gemini
      ↓
Pydantic Structured Response (MathResponse)
      ↓
CLI Output
      ↓
Wait for Next Query
```

## Available Mathematical Tools

1. **Quadratic Equation Solver (`solve_quadratic`)**:
   - Solves equations of the form $ax^2 + bx + c = 0$.
   - Supports two distinct real roots, single repeated root, and complex roots.
   - Rejects non-quadratic inputs ($a = 0$).

2. **Eigenvalue / Eigenvector Solver (`solve_eigenvalues`)**:
   - Computes eigenvalues and corresponding eigenvectors for square 2D matrices using NumPy.
   - Rejects non-square or invalid matrices.

3. **Matrix Multiplication Solver (`multiply_matrices`)**:
   - Multiplies two matrices $A \times B$ ($m \times n$ by $n \times p$).
   - Validates dimension compatibility ($\text{cols}(A) == \text{rows}(B)$).

## Setup & Installation (Windows)

1. Create a virtual environment:
   ```powershell
   python -m venv .venv
   ```

2. Activate the virtual environment:
   ```powershell
   .venv\Scripts\Activate.ps1
   ```

3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

## Environment Configuration

1. Copy `.env.example` to create your local `.env` file:
   ```powershell
   Copy-Item .env.example .env
   ```

2. Set your Gemini API key in `.env`:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```

   > **Note**: Never commit your `.env` file containing actual secrets to Git.

## Running the CLI Application

Start the interactive CLI:
```powershell
python app/main.py
```
*(or `python -m app.main`)*

### Example Session

```text
==================================================
      LLM Tool Calling Math Assistant (Gemini)    
==================================================
Enter a mathematical problem (quadratic equation,
matrix multiplication, or eigenvalue/eigenvector).
Type 'stop' or 'quit' to exit.

You: Solve the quadratic equation x^2 - 5x + 6 = 0

Assistant:
equation_to_solve: x^2 - 5x + 6 = 0
arguments:         a=1, b=-5, c=6
method_used:       solve_quadratic
solved_response:   {'discriminant': 1, 'root_type': 'two_distinct_real_roots', 'roots': [3.0, 2.0]}

You: Multiply matrix [[1, 2], [3, 4]] by [[5, 6], [7, 8]]

Assistant:
equation_to_solve: Multiply matrix [[1, 2], [3, 4]] by [[5, 6], [7, 8]]
arguments:         matrix_a=[[1, 2], [3, 4]], matrix_b=[[5, 6], [7, 8]]
method_used:       multiply_matrices
solved_response:   {'result': [[19.0, 22.0], [43.0, 50.0]], 'shape': [2, 2]}

You: quit
Goodbye!
```

## Running Tests & Verification

- **Offline Unit Test Suite (25 tests)**:
  ```powershell
  pytest -q
  ```

- **Live Connectivity Check**:
  ```powershell
  python verify_connection.py
  ```

- **Live Function Calling Verification**:
  ```powershell
  python verify_function_calling.py
  ```

- **Live End-to-End Structured Response Verification**:
  ```powershell
  python verify_cli.py
  ```
