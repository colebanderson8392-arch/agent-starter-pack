# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import sys
from unittest.mock import MagicMock, patch

import pytest

from agent_starter_pack.cli.utils.logging import handle_cli_error


class TestHandleCliError:
    """Tests for the handle_cli_error decorator."""

    @patch("agent_starter_pack.cli.utils.logging.console")
    def test_handle_cli_error_success(self, mock_console: MagicMock) -> None:
        """Test that the decorator returns the function result on success."""
        @handle_cli_error
        def success_func():
            return "success"

        result = success_func()
        assert result == "success"
        mock_console.print.assert_not_called()

    @patch("agent_starter_pack.cli.utils.logging.console")
    @patch("sys.exit")
    def test_handle_cli_error_keyboard_interrupt(
        self, mock_exit: MagicMock, mock_console: MagicMock
    ) -> None:
        """Test that the decorator handles KeyboardInterrupt."""
        @handle_cli_error
        def interrupt_func():
            raise KeyboardInterrupt()

        interrupt_func()

        mock_console.print.assert_called_once()
        assert "Operation cancelled by user" in mock_console.print.call_args[0][0]
        mock_exit.assert_called_once_with(130)

    @patch("agent_starter_pack.cli.utils.logging.console")
    @patch("sys.exit")
    def test_handle_cli_error_exception(
        self, mock_exit: MagicMock, mock_console: MagicMock
    ) -> None:
        """Test that the decorator handles general exceptions."""
        error_msg = "Something went wrong"

        @handle_cli_error
        def error_func():
            raise ValueError(error_msg)

        error_func()

        mock_console.print.assert_called_once()
        assert f"Error: {error_msg}" in mock_console.print.call_args[0][0]
        mock_exit.assert_called_once_with(1)

    def test_handle_cli_error_preserves_metadata(self) -> None:
        """Test that the decorator preserves the original function's metadata."""
        @handle_cli_error
        def decorated_func():
            """Original docstring."""
            pass

        assert decorated_func.__name__ == "decorated_func"
        assert decorated_func.__doc__ == "Original docstring."
