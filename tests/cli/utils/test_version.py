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

# Mock dependencies that might be missing in the environment before imports
if "requests" not in sys.modules:
    sys.modules["requests"] = MagicMock()
if "packaging" not in sys.modules:
    sys.modules["packaging"] = MagicMock()
    sys.modules["packaging.version"] = MagicMock()
if "rich" not in sys.modules:
    sys.modules["rich"] = MagicMock()
    sys.modules["rich.console"] = MagicMock()
    sys.modules["rich.prompt"] = MagicMock()
    sys.modules["rich.logging"] = MagicMock()
if "google.cloud" not in sys.modules:
    sys.modules["google.cloud"] = MagicMock()
if "google.cloud.aiplatform" not in sys.modules:
    sys.modules["google.cloud.aiplatform"] = MagicMock()
if "yaml" not in sys.modules:
    sys.modules["yaml"] = MagicMock()
if "cookiecutter" not in sys.modules:
    sys.modules["cookiecutter"] = MagicMock()
if "cookiecutter.main" not in sys.modules:
    sys.modules["cookiecutter.main"] = MagicMock()
if "jinja2" not in sys.modules:
    sys.modules["jinja2"] = MagicMock()

import pytest

from agent_starter_pack.cli.utils.version import (
    check_for_updates,
    display_update_message,
    get_current_version,
    get_latest_version,
)


class TestVersionUtils:
    @patch("agent_starter_pack.cli.utils.version.version")
    def test_get_current_version_installed(self, mock_version: MagicMock) -> None:
        """Test get_current_version when package is installed."""
        mock_version.return_value = "1.2.3"
        assert get_current_version() == "1.2.3"

    @patch("agent_starter_pack.cli.utils.version.version")
    def test_get_current_version_not_installed(self, mock_version: MagicMock) -> None:
        """Test get_current_version when package is not installed."""
        from importlib.metadata import PackageNotFoundError

        mock_version.side_effect = PackageNotFoundError
        assert get_current_version() == "0.0.0"

    @patch("agent_starter_pack.cli.utils.version.requests.get")
    def test_get_latest_version_success(self, mock_get: MagicMock) -> None:
        """Test get_latest_version when PyPI request is successful."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"info": {"version": "1.2.4"}}
        mock_get.return_value = mock_response
        assert get_latest_version() == "1.2.4"

    @patch("agent_starter_pack.cli.utils.version.requests.get")
    def test_get_latest_version_failure(self, mock_get: MagicMock) -> None:
        """Test get_latest_version when PyPI request fails."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        assert get_latest_version() == "0.0.0"

    @patch("agent_starter_pack.cli.utils.version.requests.get")
    def test_get_latest_version_exception(self, mock_get: MagicMock) -> None:
        """Test get_latest_version when PyPI request raises an exception."""
        mock_get.side_effect = Exception("Network error")
        assert get_latest_version() == "0.0.0"

    @patch("agent_starter_pack.cli.utils.version.get_current_version")
    @patch("agent_starter_pack.cli.utils.version.get_latest_version")
    @patch("agent_starter_pack.cli.utils.version.pkg_version.parse")
    def test_check_for_updates_available(
        self, mock_parse: MagicMock, mock_latest: MagicMock, mock_current: MagicMock
    ) -> None:
        """Test check_for_updates when an update is available."""
        mock_current.return_value = "1.0.0"
        mock_latest.return_value = "1.1.0"

        # Mocking pkg_version.parse to return comparable objects
        v_current = MagicMock()
        v_latest = MagicMock()
        v_latest.__gt__.return_value = True

        mock_parse.side_effect = [v_latest, v_current]

        needs_update, current, latest = check_for_updates()
        assert needs_update is True
        assert current == "1.0.0"
        assert latest == "1.1.0"

    @patch("agent_starter_pack.cli.utils.version.get_current_version")
    @patch("agent_starter_pack.cli.utils.version.get_latest_version")
    @patch("agent_starter_pack.cli.utils.version.pkg_version.parse")
    def test_check_for_updates_not_available(
        self, mock_parse: MagicMock, mock_latest: MagicMock, mock_current: MagicMock
    ) -> None:
        """Test check_for_updates when no update is available."""
        mock_current.return_value = "1.1.0"
        mock_latest.return_value = "1.1.0"

        v_current = MagicMock()
        v_latest = MagicMock()
        v_latest.__gt__.return_value = False

        mock_parse.side_effect = [v_latest, v_current]

        needs_update, current, latest = check_for_updates()
        assert needs_update is False
        assert current == "1.1.0"
        assert latest == "1.1.0"

    @patch("agent_starter_pack.cli.utils.version.check_for_updates")
    @patch("agent_starter_pack.cli.utils.version.console")
    def test_display_update_message_needs_update(
        self, mock_console: MagicMock, mock_check: MagicMock
    ) -> None:
        """Test display_update_message when an update is available."""
        mock_check.return_value = (True, "1.0.0", "1.1.0")

        display_update_message()

        assert mock_console.print.called
        # Check if version numbers are in the output
        calls = [call[0][0] for call in mock_console.print.call_args_list]
        assert any("1.0.0" in call and "1.1.0" in call for call in calls)

    @patch("agent_starter_pack.cli.utils.version.check_for_updates")
    @patch("agent_starter_pack.cli.utils.version.console")
    def test_display_update_message_no_update(
        self, mock_console: MagicMock, mock_check: MagicMock
    ) -> None:
        """Test display_update_message when no update is available."""
        mock_check.return_value = (False, "1.1.0", "1.1.0")

        display_update_message()

        assert not mock_console.print.called

    @patch("agent_starter_pack.cli.utils.version.check_for_updates")
    @patch("agent_starter_pack.cli.utils.version.logging.debug")
    def test_display_update_message_exception(
        self, mock_debug: MagicMock, mock_check: MagicMock
    ) -> None:
        """Test display_update_message handles exceptions gracefully."""
        mock_check.side_effect = Exception("Something went wrong")

        # Should not raise exception
        display_update_message()

        assert mock_debug.called
        assert "Error checking for updates" in mock_debug.call_args[0][0]
