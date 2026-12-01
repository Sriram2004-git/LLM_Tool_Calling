"""Gemini API client integration module with function calling and Pydantic structured output."""

import json

from google import genai
from google.genai import types

from app.config import get_gemini_api_key, get_gemini_model
from app.models.responses import MathResponse
from app.tools.quadratic import solve_quadratic
from app.tools.eigenvalue import solve_eigenvalues
from app.tools.matrix import multiply_matrices
from app.services.tool_executor import execute_tool


SYSTEM_INSTRUCTION = (
    "You are a mathematical assistant with access to three mathematical tools:\n"
    "1. `solve_quadratic`: Solves quadratic equations of the form ax^2 + bx + c = 0.\n"
    "2. `solve_eigenvalues`: Computes eigenvalues and eigenvectors of a square matrix.\n"
    "3. `multiply_matrices`: Multiplies two compatible matrices.\n\n"

    "When a user's request requires one of these mathematical operations, "
    "you MUST call the appropriate tool with accurate arguments.\n"

    "Do not calculate the mathematical results yourself. "
    "The Python tool result is authoritative. "
    "Rely strictly on the tool execution result.\n\n"

    "When providing the final structured response conforming to MathResponse:\n"
    "- `equation_to_solve`: The user's original mathematical equation or problem.\n"
    "- `arguments`: A string representation of the arguments used to execute the tool.\n"
    "- `method_used`: The exact name of the tool called.\n"
    "- `solved_response`: The complete mathematical result returned by the tool, "
    "serialized as a string.\n\n"

    "IMPORTANT OUTPUT RULES:\n"
    "- The mathematical tool result is authoritative.\n"
    "- Do not recalculate or reinterpret the tool result.\n"
    "- Preserve the complete tool result.\n"
    "- Never flatten nested matrices or arrays.\n"
    "- Never rename dictionary keys.\n"
    "- Never move values between fields.\n"
    "- Never truncate any part of the tool result.\n"
    "- Preserve the order and structure of nested lists.\n"
    "- `solved_response` must contain the complete tool result as a string."
)


def get_gemini_client(api_key: str | None = None) -> genai.Client:
    """Create and return an authenticated Gemini API client.

    Args:
        api_key: Optional explicit API key. If omitted, loads from environment.

    Returns:
        Authenticated genai.Client instance.
    """
    key = api_key if api_key is not None else get_gemini_api_key()
    return genai.Client(api_key=key)


def generate_text(
    prompt: str,
    client: genai.Client | None = None,
    model: str | None = None,
) -> str:
    """Generate basic text using the configured Gemini model.

    Args:
        prompt: The input prompt string.
        client: Optional pre-initialized genai.Client.
        model: Optional model name.

    Returns:
        Generated text response.
    """
    active_client = client if client is not None else get_gemini_client()
    active_model = model if model is not None else get_gemini_model()

    response = active_client.models.generate_content(
        model=active_model,
        contents=prompt,
    )

    return response.text or ""


def process_query(
    query: str,
    client: genai.Client | None = None,
    model: str | None = None,
) -> MathResponse:
    """Execute the end-to-end manual tool-calling workflow.

    Flow:

        User Query
            ↓
        Gemini decides which tool to call
            ↓
        Application executes the selected Python tool
            ↓
        Tool result is serialized deterministically
            ↓
        Gemini generates structured MathResponse
            ↓
        Pydantic validates the response

    Args:
        query: User input prompt or mathematical question.
        client: Optional pre-initialized genai.Client.
        model: Optional target model name.

    Returns:
        Validated MathResponse Pydantic object.
    """

    active_client = client if client is not None else get_gemini_client()
    active_model = model if model is not None else get_gemini_model()

    # ------------------------------------------------------------------
    # Available mathematical tools
    # ------------------------------------------------------------------
    tools = [
        solve_quadratic,
        solve_eigenvalues,
        multiply_matrices,
    ]

    # ------------------------------------------------------------------
    # First Gemini turn.
    #
    # IMPORTANT:
    # Automatic Function Calling (AFC) is disabled intentionally.
    # Gemini only decides which tool should be called.
    # The application executes the selected tool explicitly.
    # ------------------------------------------------------------------
    config_turn_1 = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=tools,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        ),
    )

    user_content = types.Content(
        role="user",
        parts=[
            types.Part.from_text(text=query)
        ],
    )

    response = active_client.models.generate_content(
        model=active_model,
        contents=[user_content],
        config=config_turn_1,
    )

    # ------------------------------------------------------------------
    # Gemini requested a mathematical tool.
    # ------------------------------------------------------------------
    if response.function_calls:
        function_call = response.function_calls[0]

        tool_name = function_call.name
        tool_args = (
            dict(function_call.args)
            if function_call.args
            else {}
        )

        # --------------------------------------------------------------
        # Execute the selected Python tool explicitly.
        # --------------------------------------------------------------
        tool_result = execute_tool(
            tool_name,
            tool_args,
        )

        # --------------------------------------------------------------
        # Serialize the tool result deterministically.
        #
        # Example:
        #
        # {
        #     "result": [[19, 22], [43, 50]],
        #     "shape": [2, 2]
        # }
        #
        # becomes:
        #
        # '{"result":[[19,22],[43,50]],"shape":[2,2]}'
        # --------------------------------------------------------------
        tool_result_text = json.dumps(
            tool_result,
            ensure_ascii=False,
            separators=(",", ":"),
        )

        # --------------------------------------------------------------
        # Send the exact serialized tool result back to Gemini.
        # --------------------------------------------------------------
        fn_part = types.Part.from_function_response(
            name=tool_name,
            response={
                "result": tool_result_text,
            },
        )

        # --------------------------------------------------------------
        # Build the conversation history.
        # --------------------------------------------------------------
        conversation_history = [
            user_content,
            response.candidates[0].content,
            types.Content(
                role="user",
                parts=[fn_part],
            ),
        ]

        # --------------------------------------------------------------
        # Ask Gemini for the final Pydantic structured response.
        # --------------------------------------------------------------
        config_turn_2 = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            response_schema=MathResponse,
        )

        final_response = active_client.models.generate_content(
            model=active_model,
            contents=conversation_history,
            config=config_turn_2,
        )

        # --------------------------------------------------------------
        # Parse Gemini's structured response.
        # --------------------------------------------------------------
        if isinstance(final_response.parsed, MathResponse):
            return final_response.parsed

        if isinstance(final_response.parsed, dict):
            return MathResponse.model_validate(
                final_response.parsed
            )

        if final_response.text:
            try:
                return MathResponse.model_validate_json(
                    final_response.text
                )
            except Exception:
                pass

        # --------------------------------------------------------------
        # Deterministic fallback.
        #
        # If Gemini fails to produce a valid structured response,
        # return the actual Python tool result instead of asking the
        # LLM to reconstruct it.
        # --------------------------------------------------------------
        formatted_args = (
            ", ".join(
                f"{key}={value}"
                for key, value in tool_args.items()
            )
            if tool_args
            else None
        )

        return MathResponse(
            equation_to_solve=query,
            arguments=formatted_args,
            method_used=tool_name,
            solved_response=tool_result_text,
        )

    # ------------------------------------------------------------------
    # No tool call.
    #
    # This handles requests where Gemini does not select one of the
    # mathematical tools.
    # ------------------------------------------------------------------
    config_direct = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        response_mime_type="application/json",
        response_schema=MathResponse,
    )

    direct_response = active_client.models.generate_content(
        model=active_model,
        contents=[user_content],
        config=config_direct,
    )

    if isinstance(direct_response.parsed, MathResponse):
        return direct_response.parsed

    if isinstance(direct_response.parsed, dict):
        return MathResponse.model_validate(
            direct_response.parsed
        )

    if direct_response.text:
        try:
            return MathResponse.model_validate_json(
                direct_response.text
            )
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Final fallback.
    # ------------------------------------------------------------------
    return MathResponse(
        equation_to_solve=query,
        arguments=None,
        method_used="none",
        solved_response=(
            direct_response.text
            or "No calculation was performed."
        ),
    )