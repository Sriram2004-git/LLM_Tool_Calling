"""Pydantic structured response models."""

from typing import Any
from pydantic import BaseModel


class MathResponse(BaseModel):
    """Structured response model for mathematical tool calling results.

    Attributes:
        equation_to_solve: The original mathematical equation, expression, or problem.
        arguments: The arguments or parameters needed to execute the mathematical tool.
        method_used: The mathematical tool or method used to solve the request.
        solved_response: The result produced by the mathematical tool.
    """

    equation_to_solve: str
    arguments: str | None = None
    method_used: str
    solved_response: Any