import unittest
from unittest.mock import patch
from types import SimpleNamespace
from openai import OpenAIError

from app.ai import (
    process_message,
    parse_arguments,
    MAX_API_CALLS,
    MAX_TOOL_CALLS
)


def make_response(tool_calls=None, message="Done",
                  status="completed"):
    return SimpleNamespace(
        output=tool_calls or [],
        output_text=message,
        status=status
    )


def make_tool_call(call_id="call_1"):
    return SimpleNamespace(
        type="function_call",
        name="get_entries",
        arguments="{}",
        call_id=call_id
    )


class TestAISafeguards(unittest.TestCase):

    @patch("app.ai.ask_llm")
    def test_normal_response(self, mock_llm):
        mock_llm.return_value = make_response(
            message="Hello!"
        )

        result = process_message("Hello")

        self.assertTrue(result["success"])
        self.assertEqual(result["message"], "Hello!")
        mock_llm.assert_called_once()

    @patch("app.ai.execute_tool")
    @patch("app.ai.ask_llm")
    def test_successful_tool_execution(
        self, mock_llm, mock_tool
    ):
        mock_llm.side_effect = [
            make_response([make_tool_call()]),
            make_response(message="Entries retrieved")
        ]

        mock_tool.return_value = {
            "success": True,
            "data": []
        }

        result = process_message("Show my entries")

        self.assertTrue(result["success"])
        self.assertEqual(mock_llm.call_count, 2)
        mock_tool.assert_called_once()

    @patch("app.ai.execute_tool")
    @patch("app.ai.ask_llm")
    def test_api_call_limit(self, mock_llm, mock_tool):
        mock_llm.return_value = make_response(
            [make_tool_call()]
        )

        mock_tool.return_value = {"success": True}

        result = process_message("Repeated request")

        self.assertFalse(result["success"])
        self.assertEqual(
            mock_llm.call_count, MAX_API_CALLS
        )
        self.assertEqual(
            mock_tool.call_count, MAX_API_CALLS - 1
        )

    @patch("app.ai.execute_tool")
    @patch("app.ai.ask_llm")
    def test_tool_call_limit(self, mock_llm, mock_tool):
        mock_llm.return_value = make_response([
            make_tool_call(f"call_{i}")
            for i in range(MAX_TOOL_CALLS + 1)
        ])

        result = process_message("Too many tools")

        self.assertFalse(result["success"])
        mock_tool.assert_not_called()

    @patch("app.ai.ask_llm")
    def test_openai_failure(self, mock_llm):
        mock_llm.side_effect = OpenAIError(
            "Internal sensitive error"
        )

        result = process_message("Hello")

        self.assertFalse(result["success"])
        self.assertNotIn(
            "Internal sensitive error",
            result["message"]
        )

    @patch("app.ai.execute_tool")
    @patch("app.ai.ask_llm")
    def test_incomplete_response(
        self, mock_llm, mock_tool
    ):
        mock_llm.return_value = make_response(
            tool_calls=[make_tool_call()],
            status="incomplete"
        )

        result = process_message("Show entries")

        self.assertFalse(result["success"])
        mock_tool.assert_not_called()

    def test_invalid_json(self):
        with self.assertRaises(ValueError):
            parse_arguments("invalid json")

    def test_non_dictionary_arguments(self):
        with self.assertRaises(ValueError):
            parse_arguments("[1, 2, 3]")

    def test_valid_arguments(self):
        result = parse_arguments(
            '{"date": "2026-12-05"}'
        )

        self.assertEqual(
            result, {"date": "2026-12-05"}
        )

    @patch("app.ai.execute_tool")
    @patch("app.ai.ask_llm")
    def test_tool_execution_failure(
        self, mock_llm, mock_tool
    ):
        mock_llm.side_effect = [
            make_response([make_tool_call()]),
            make_response(message="Operation failed")
        ]

        mock_tool.side_effect = RuntimeError(
            "Sensitive database error"
        )

        result = process_message("Show entries")

        self.assertEqual(
            result["message"], "Operation failed"
        )

        submitted_items = mock_llm.call_args.args[1]

        self.assertIn(
            "Tool execution failed",
            submitted_items[-1]["output"]
        )

        self.assertNotIn(
            "Sensitive database error",
            submitted_items[-1]["output"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
