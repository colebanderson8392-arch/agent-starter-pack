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

import unittest
from unittest.mock import MagicMock, patch

from importlib.metadata import PackageNotFoundError
from agent_starter_pack.cli.utils.version import (
    get_current_version,
    get_latest_version,
    check_for_updates,
    display_update_message,
    PACKAGE_NAME
)

class TestVersionUtils(unittest.TestCase):
    """Test cases for version checking utilities."""

    @patch("agent_starter_pack.cli.utils.version.version")
    def test_get_current_version_success(self, mock_version):
        """Test successful retrieval of current version."""
        mock_version.return_value = "1.2.3"
        assert get_current_version() == "1.2.3"
        mock_version.assert_called_once_with(PACKAGE_NAME)

    @patch("agent_starter_pack.cli.utils.version.version")
    def test_get_current_version_not_found(self, mock_version):
        """Test current version retrieval when package is not installed."""
        mock_version.side_effect = PackageNotFoundError
        assert get_current_version() == "0.0.0"

    @patch("agent_starter_pack.cli.utils.version.requests.get")
    def test_get_latest_version_success(self, mock_get):
        """Test successful retrieval of latest version from PyPI."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"info": {"version": "1.2.4"}}
        mock_get.return_value = mock_response

        assert get_latest_version() == "1.2.4"
        mock_get.assert_called_once_with(f"https://pypi.org/pypi/{PACKAGE_NAME}/json", timeout=2)

    @patch("agent_starter_pack.cli.utils.version.requests.get")
    def test_get_latest_version_failure(self, mock_get):
        """Test latest version retrieval when PyPI returns non-200."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        assert get_latest_version() == "0.0.0"

    @patch("agent_starter_pack.cli.utils.version.requests.get")
    def test_get_latest_version_exception(self, mock_get):
        """Test latest version retrieval when a request exception occurs."""
        mock_get.side_effect = Exception("Connection error")
        assert get_latest_version() == "0.0.0"

    @patch("agent_starter_pack.cli.utils.version.get_latest_version")
    @patch("agent_starter_pack.cli.utils.version.get_current_version")
    def test_check_for_updates_needed(self, mock_current, mock_latest):
        """Test check_for_updates when an update is available."""
        mock_current.return_value = "1.2.3"
        mock_latest.return_value = "1.2.4"

        needs_update, current, latest = check_for_updates()
        assert needs_update is True
        assert current == "1.2.3"
        assert latest == "1.2.4"

    @patch("agent_starter_pack.cli.utils.version.get_latest_version")
    @patch("agent_starter_pack.cli.utils.version.get_current_version")
    def test_check_for_updates_not_needed(self, mock_current, mock_latest):
        """Test check_for_updates when no update is available."""
        mock_current.return_value = "1.2.4"
        mock_latest.return_value = "1.2.4"

        needs_update, current, latest = check_for_updates()
        assert needs_update is False

        mock_current.return_value = "1.2.5"
        mock_latest.return_value = "1.2.4"
        needs_update, current, latest = check_for_updates()
        assert needs_update is False

    @patch("agent_starter_pack.cli.utils.version.console")
    @patch("agent_starter_pack.cli.utils.version.check_for_updates")
    def test_display_update_message_needs_update(self, mock_check, mock_console):
        """Test display_update_message when an update is available."""
        mock_check.return_value = (True, "1.2.3", "1.2.4")

        display_update_message()

        # Check that console.print was called. We check for parts of the strings.
        calls = [call[0][0] for call in mock_console.print.call_args_list]
        assert any("Update available: 1.2.3 → 1.2.4" in call for call in calls)
        assert any("pip install --upgrade" in call for call in calls)

    @patch("agent_starter_pack.cli.utils.version.console")
    @patch("agent_starter_pack.cli.utils.version.check_for_updates")
    def test_display_update_message_no_update(self, mock_check, mock_console):
        """Test display_update_message when no update is available."""
        mock_check.return_value = (False, "1.2.4", "1.2.4")

        display_update_message()

        mock_console.print.assert_not_called()

    @patch("agent_starter_pack.cli.utils.version.check_for_updates")
    def test_display_update_message_exception_handled(self, mock_check):
        """Test that exceptions in display_update_message are caught and handled."""
        mock_check.side_effect = Exception("Unexpected error")

        # This should not raise an exception
        display_update_message()
