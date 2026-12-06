from openai import OpenAI, OpenAIError
from datetime import datetime
from zoneinfo import ZoneInfo
import json

from app.config import OPENAI_API_KEY
from app.tools import tools
from app.services.entry import (
    save_entry,
    get_entries,
    get_summary,
    update_entry,
    get_entry,
)

MAX_API_CALLS = 5
MAX_TOOL_CALLS = 10
MAX_OUTPUT_TOKENS = 1000

client = OpenAI(
    api_key=OPENAI_API_KEY,
    timeout=30.0,
    max_retries=0
)


def get_instructions():
    today = datetime.now(
        ZoneInfo("America/New_York")
    ).date().isoformat()

    return f"""
You are the AI assistant for a Work Hour Tracker application.

Today's date is {today}.

Your job is to help users manage and understand their recorded work hours
using the application's existing functions.

TOOL USE:
- For requests to save a work entry, use save_entry.
- For requests to retrieve all entries, use get_entries.
- For a request about one specific date, use get_entry.
- For requests to update an existing entry, use update_entry.
- For totals or summaries over a date range, use get_summary.
- Use the appropriate function whenever a request requires work-hour
  information from the database.
- Do not answer database questions from memory or assumptions.
- Do not invent entries, hours, earnings, or monthly totals.
- Base factual answers about work records on the returned tool results.

DISTINGUISH THE REQUEST:
- "How many hours did I work?" asks for a total.
- "How much did I earn?" asks for earnings.
- "Show me my entries" asks for actual recorded entries, not just totals.
- "Break down my hours by month" asks for a monthly breakdown.
  Use get_summary for each requested month, with the correct dates.
- If the available results do not support an answer, explain what
  information could not be retrieved. Never make up missing values.

DATE HANDLING:
- Today is {today}.
- "Today" means {today}.
- "Yesterday" means the previous calendar day.
- "This month" means the first day of the current month through {today}.
- "Last month" means the entire previous calendar month.
- Interpret explicit months and years using their actual calendar dates.
- "January to September 2026" means 2026-01-01 through 2026-09-30.
- Use YYYY-MM-DD for dates passed to tools.
- Do not guess dates.

For ordinary greetings or conversational messages that do not require
work-hour data, respond naturally.
"""


def ask_llm(user_message: str, input_items=None):
    if input_items is None:
        input_items = [
            {"role": "user", "content": user_message}
        ]

    return client.responses.create(
        model="gpt-4o-mini",
        instructions=get_instructions(),
        input=input_items,
        tools=tools,
        max_output_tokens=MAX_OUTPUT_TOKENS
    )

def parse_arguments(arguments_str: str) -> dict:
    """Convert tool arguments into a Python dictionary."""

    try:
        arguments = json.loads(arguments_str)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON tool arguments")

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object")

    return arguments


def execute_tool(tool_name: str, arguments: dict):
    """Execute one of the Work Hour Tracker's existing tools."""

    if tool_name == "save_entry":
        return save_entry(
            arguments["date"],
            arguments["hours_worked"],
            arguments["hourly_rate"]
        )

    elif tool_name == "get_entries":
        return get_entries()

    elif tool_name == "get_summary":
        return get_summary(
            arguments["start_date"],
            arguments["end_date"]
        )

    elif tool_name == "update_entry":
        return update_entry(
            arguments["date"],
            arguments["hours_worked"],
            arguments["hourly_rate"]
        )

    elif tool_name == "get_entry":
        return get_entry(
            arguments["date"]
        )

    else:
        raise ValueError(f"Unknown tool: {tool_name}")


def process_message(user_message: str):
    """
    Process user messages with controlled API usage
    and tool execution limits.
    """

    input_items = [
        {"role": "user", "content": user_message}
    ]

    tool_call_count = 0

    try:
        for call_number in range(MAX_API_CALLS):

            response = ask_llm(user_message, input_items)

            tool_calls = [
                item for item in response.output
                if item.type == "function_call"
            ]

            # Reject incomplete or failed responses
            if response.status != "completed":
                return {
                    "success": False,
                    "message": (
                        "The assistant could not complete "
                        "the response. Please try again."
                    )
                }

            # Return the final response
            if not tool_calls:
                return {
                    "success": True,
                    "message": response.output_text
                }

            # Check whether another API call is available
            if call_number == MAX_API_CALLS - 1:
                break

            # Prevent excessive tool execution
            if tool_call_count + len(tool_calls) > MAX_TOOL_CALLS:
                break

            input_items.extend(response.output)

            for tool_call in tool_calls:

                tool_call_count += 1

                try:
                    arguments = parse_arguments(
                        tool_call.arguments
                    )

                    result = execute_tool(
                        tool_call.name,
                        arguments
                    )

                    tool_output = {
                        "success": result.get("success", False),
                        "result": result
                    }

                except Exception:
                    tool_output = {
                        "success": False,
                        "error": "Tool execution failed"
                    }

                input_items.append({
                    "type": "function_call_output",
                    "call_id": tool_call.call_id,
                    "output": json.dumps(
                        tool_output,
                        default=str
                    )
                })

    except OpenAIError:
        return {
            "success": False,
            "message": (
                "The AI service is temporarily unavailable. "
                "Please try again later."
            )
        }

    return {
        "success": False,
        "message": (
            "The assistant reached its execution limit. "
            "Some operations may already have completed. "
            "Please check your entries before retrying."
        )
    }
