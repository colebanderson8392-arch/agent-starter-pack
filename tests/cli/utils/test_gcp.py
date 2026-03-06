import subprocess
from unittest.mock import MagicMock

import pytest

from agent_starter_pack.cli.utils.gcp import enable_vertex_ai_api


@pytest.fixture
def mock_console(mocker):
    console = MagicMock()
    mocker.patch("agent_starter_pack.cli.utils.gcp._get_console", return_value=console)
    return console


@pytest.fixture
def mock_run_gcloud(mocker):
    return mocker.patch("agent_starter_pack.cli.utils.gcp.run_gcloud_command")


@pytest.fixture
def mock_test_vertex_connection(mocker):
    return mocker.patch("agent_starter_pack.cli.utils.gcp._test_vertex_connection")


@pytest.fixture
def mock_credentials_and_token(mocker):
    return mocker.patch(
        "agent_starter_pack.cli.utils.gcp._get_credentials_and_token",
        return_value=(MagicMock(), "test-project", "fake-token"),
    )


@pytest.fixture
def mock_time(mocker):
    return mocker.patch("agent_starter_pack.cli.utils.gcp.time")


def test_enable_vertex_ai_api_success(
    mock_console,
    mock_run_gcloud,
    mock_test_vertex_connection,
    mock_credentials_and_token,
    mock_time,
):
    # Setup
    mock_test_vertex_connection.return_value = (True, None)
    mock_time.time.side_effect = [0, 0]  # start_time, first check

    # Execute
    result = enable_vertex_ai_api("test-project", "test-context")

    # Assert
    assert result is True
    mock_run_gcloud.assert_called_once_with(
        [
            "services",
            "enable",
            "aiplatform.googleapis.com",
            "--project",
            "test-project",
        ],
        check=True,
        capture_output=True,
    )
    mock_credentials_and_token.assert_called_once()
    mock_test_vertex_connection.assert_called_once_with(
        "test-project", "fake-token", "test-context"
    )
    mock_console.print.assert_any_call("Enabling Vertex AI API...")
    mock_console.print.assert_any_call("✓ Vertex AI API enabled successfully")
    mock_console.print.assert_any_call("✓ Vertex AI API is now available")


def test_enable_vertex_ai_api_wait_for_propagation(
    mock_console,
    mock_run_gcloud,
    mock_test_vertex_connection,
    mock_credentials_and_token,
    mock_time,
):
    # Setup
    mock_test_vertex_connection.side_effect = [(False, "not ready"), (True, None)]
    mock_time.time.side_effect = [0, 0, 10]  # start_time, first check, second check

    # Execute
    result = enable_vertex_ai_api("test-project", "test-context")

    # Assert
    assert result is True
    assert mock_test_vertex_connection.call_count == 2
    mock_time.sleep.assert_called_once_with(10)
    mock_console.print.assert_any_call("⏳ Still waiting for API propagation...")
    mock_console.print.assert_any_call("✓ Vertex AI API is now available")


def test_enable_vertex_ai_api_timeout(
    mock_console,
    mock_run_gcloud,
    mock_test_vertex_connection,
    mock_credentials_and_token,
    mock_time,
):
    # Setup
    mock_test_vertex_connection.return_value = (False, "not ready")
    # Simulate time passing beyond max_wait_time (180s)
    mock_time.time.side_effect = [0, 0, 100, 200]

    # Execute
    result = enable_vertex_ai_api("test-project", "test-context")

    # Assert
    assert result is True  # Function returns True even on timeout
    assert mock_test_vertex_connection.call_count == 2
    assert mock_time.sleep.call_count == 2
    mock_console.print.assert_any_call("⏳ Still waiting for API propagation...")
    mock_console.print.assert_any_call(
        "⚠️ API propagation took longer than expected, but continuing...",
        style="yellow",
    )


def test_enable_vertex_ai_api_gcloud_error(
    mock_console,
    mock_run_gcloud,
    mock_test_vertex_connection,
    mock_credentials_and_token,
    mock_time,
):
    # Setup
    error = subprocess.CalledProcessError(1, "gcloud", stderr="API error")
    mock_run_gcloud.side_effect = error

    # Execute
    result = enable_vertex_ai_api("test-project", "test-context")

    # Assert
    assert result is False
    mock_run_gcloud.assert_called_once()
    mock_test_vertex_connection.assert_not_called()
    mock_console.print.assert_any_call(
        "Failed to enable Vertex AI API: API error", style="bold red"
    )
