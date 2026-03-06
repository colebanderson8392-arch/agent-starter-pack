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

"""Tests for logging utility functions."""

from unittest.mock import MagicMock, patch
import pytest
import sys

from agent_starter_pack.cli.utils.logging import display_welcome_banner, handle_cli_error

@pytest.fixture
def mock_console():
    """Mock rich console for testing output."""
    with patch("agent_starter_pack.cli.utils.logging.console") as mock:
        yield mock

def test_display_welcome_banner_enhance_mode(mock_console):
    """Test display_welcome_banner with enhance_mode=True."""
    display_welcome_banner(enhance_mode=True)

    # Check if expected strings are in any of the console.print calls
    calls = [call.args[0] for call in mock_console.print.call_args_list]
    assert any("=== Google Cloud Agent Starter Pack 🚀===" in str(c) for c in calls)
    assert any("Enhancing your existing project" in str(c) for c in calls)

def test_display_welcome_banner_agent_garden(mock_console):
    """Test display_welcome_banner with agent_garden=True."""
    display_welcome_banner(agent_garden=True)

    calls = [call.args[0] for call in mock_console.print.call_args_list]
    assert any("=== Welcome to Agent Garden! 🌱 ===" in str(c) for c in calls)
    assert any("Google Cloud - Agent Starter Pack" in str(c) for c in calls)

def test_display_welcome_banner_adk_agent(mock_console):
    """Test display_welcome_banner with adk@ agent."""
    display_welcome_banner(agent="adk@live")

    calls = [call.args[0] for call in mock_console.print.call_args_list]
    assert any("=== Welcome to [link=https://github.com/google/adk-samples]google/adk-samples[/link]! ✨ ===" in str(c) for c in calls)

def test_display_welcome_banner_default(mock_console):
    """Test display_welcome_banner with default parameters."""
    display_welcome_banner()

    calls = [call.args[0] for call in mock_console.print.call_args_list]
    assert any("=== Google Cloud Agent Starter Pack 🚀===" in str(c) for c in calls)
    assert any("Welcome to the Agent Starter Pack!" in str(c) for c in calls)

def test_handle_cli_error_success(mock_console):
    """Test handle_cli_error decorator with successful execution."""
    @handle_cli_error
    def success_func():
        return "success"

    assert success_func() == "success"
    mock_console.print.assert_not_called()

def test_handle_cli_error_keyboard_interrupt(mock_console):
    """Test handle_cli_error decorator with KeyboardInterrupt."""
    @handle_cli_error
    def interrupt_func():
        raise KeyboardInterrupt()

    with pytest.raises(SystemExit) as excinfo:
        interrupt_func()

    assert excinfo.value.code == 130
    mock_console.print.assert_called_once()
    assert "Operation cancelled by user" in mock_console.print.call_args[0][0]

def test_handle_cli_error_generic_exception(mock_console):
    """Test handle_cli_error decorator with generic Exception."""
    @handle_cli_error
    def error_func():
        raise ValueError("test error")

    with pytest.raises(SystemExit) as excinfo:
        error_func()

    assert excinfo.value.code == 1
    mock_console.print.assert_called_once()
    assert "Error: test error" in mock_console.print.call_args[0][0]
