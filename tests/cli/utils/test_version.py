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

"""Tests for version utility functions."""

from unittest.mock import MagicMock, patch

import pytest
from importlib.metadata import PackageNotFoundError
from agent_starter_pack.cli.utils.version import (
    get_current_version,
    get_latest_version,
    check_for_updates,
    display_update_message,
)


def test_get_current_version_success():
    """Test get_current_version when the package is installed."""
    with patch("agent_starter_pack.cli.utils.version.version") as mock_version:
        mock_version.return_value = "1.2.3"
        assert get_current_version() == "1.2.3"
        mock_version.assert_called_once_with("agent-starter-pack")


def test_get_current_version_failure():
    """Test get_current_version when the package is not installed."""
    with patch("agent_starter_pack.cli.utils.version.version") as mock_version:
        mock_version.side_effect = PackageNotFoundError
        assert get_current_version() == "0.0.0"


def test_get_latest_version_success():
    """Test get_latest_version with a successful PyPI response."""
    with patch("agent_starter_pack.cli.utils.version.requests.get") as mock_get:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"info": {"version": "2.0.0"}}
        mock_get.return_value = mock_response

        assert get_latest_version() == "2.0.0"
        mock_get.assert_called_once_with(
            "https://pypi.org/pypi/agent-starter-pack/json", timeout=2
        )


def test_get_latest_version_failure_non_200():
    """Test get_latest_version with a non-200 PyPI response."""
    with patch("agent_starter_pack.cli.utils.version.requests.get") as mock_get:
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        assert get_latest_version() == "0.0.0"


def test_get_latest_version_failure_exception():
    """Test get_latest_version when an exception occurs."""
    with patch("agent_starter_pack.cli.utils.version.requests.get") as mock_get:
        mock_get.side_effect = Exception("Connection error")
        assert get_latest_version() == "0.0.0"


def test_check_for_updates_available():
    """Test check_for_updates when a newer version is available."""
    with patch(
        "agent_starter_pack.cli.utils.version.get_current_version"
    ) as mock_current, patch(
        "agent_starter_pack.cli.utils.version.get_latest_version"
    ) as mock_latest:
        mock_current.return_value = "1.0.0"
        mock_latest.return_value = "1.1.0"

        needs_update, current, latest = check_for_updates()
        assert needs_update is True
        assert current == "1.0.0"
        assert latest == "1.1.0"


def test_check_for_updates_not_available():
    """Test check_for_updates when no newer version is available."""
    with patch(
        "agent_starter_pack.cli.utils.version.get_current_version"
    ) as mock_current, patch(
        "agent_starter_pack.cli.utils.version.get_latest_version"
    ) as mock_latest:
        mock_current.return_value = "1.1.0"
        mock_latest.return_value = "1.1.0"

        needs_update, current, latest = check_for_updates()
        assert needs_update is False


def test_display_update_message_needs_update():
    """Test display_update_message when an update is available."""
    with patch(
        "agent_starter_pack.cli.utils.version.check_for_updates"
    ) as mock_check, patch("agent_starter_pack.cli.utils.version.console") as mock_console:
        mock_check.return_value = (True, "1.0.0", "1.1.0")

        display_update_message()

        # Check if the update message was printed.
        # We look for the presence of versions in the calls.
        found_update_msg = False
        for call in mock_console.print.call_args_list:
            if "1.0.0 → 1.1.0" in str(call):
                found_update_msg = True
                break
        assert found_update_msg is True


def test_display_update_message_no_update():
    """Test display_update_message when no update is available."""
    with patch(
        "agent_starter_pack.cli.utils.version.check_for_updates"
    ) as mock_check, patch("agent_starter_pack.cli.utils.version.console") as mock_console:
        mock_check.return_value = (False, "1.1.0", "1.1.0")

        display_update_message()

        assert mock_console.print.call_count == 0
