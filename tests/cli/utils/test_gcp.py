"""Tests for GCP utility functions."""

import pytest
from unittest.mock import MagicMock
import google.auth.exceptions
import requests.exceptions

from agent_starter_pack.cli.utils.gcp import verify_credentials_and_vertex, _AUTH_ERROR_MESSAGE

@pytest.fixture
def mock_get_credentials_and_token(mocker):
    mock_creds = MagicMock()
    return mocker.patch(
        "agent_starter_pack.cli.utils.gcp._get_credentials_and_token",
        return_value=(mock_creds, "test-project", "test-token")
    )

@pytest.fixture
def mock_test_vertex_connection(mocker):
    return mocker.patch(
        "agent_starter_pack.cli.utils.gcp._test_vertex_connection",
        return_value=(True, None)
    )

@pytest.fixture
def mock_get_account_from_credentials(mocker):
    return mocker.patch(
        "agent_starter_pack.cli.utils.gcp._get_account_from_credentials",
        return_value="test@example.com"
    )

@pytest.fixture
def mock_get_account_from_gcloud(mocker):
    return mocker.patch(
        "agent_starter_pack.cli.utils.gcp._get_account_from_gcloud",
        return_value="gcloud@example.com"
    )

@pytest.fixture
def mock_enable_vertex_ai_api(mocker):
    return mocker.patch(
        "agent_starter_pack.cli.utils.gcp.enable_vertex_ai_api",
        return_value=True
    )

@pytest.fixture
def mock_confirm_ask(mocker):
    return mocker.patch(
        "rich.prompt.Confirm.ask",
        return_value=True
    )

@pytest.fixture
def mock_console(mocker):
    return mocker.patch("agent_starter_pack.cli.utils.gcp._get_console")

def test_verify_credentials_and_vertex_success_auto_approve(
    mock_get_credentials_and_token,
    mock_test_vertex_connection
):
    """Test happy path with auto_approve=True."""
    result = verify_credentials_and_vertex(auto_approve=True)
    assert result == {"project": "test-project", "account": "N/A"}
    mock_test_vertex_connection.assert_called_once_with("test-project", "test-token", None)

def test_verify_credentials_and_vertex_success_interactive(
    mock_get_credentials_and_token,
    mock_test_vertex_connection,
    mock_get_account_from_credentials
):
    """Test happy path with auto_approve=False."""
    result = verify_credentials_and_vertex(auto_approve=False)
    assert result == {"project": "test-project", "account": "test@example.com"}

def test_verify_credentials_and_vertex_api_not_enabled_auto_approve(
    mock_get_credentials_and_token,
    mock_test_vertex_connection
):
    """Test API not enabled with auto_approve=True raises an exception."""
    mock_test_vertex_connection.return_value = (False, "api_not_enabled")

    with pytest.raises(Exception, match="Vertex AI API is not enabled in project 'test-project'"):
        verify_credentials_and_vertex(auto_approve=True)

def test_verify_credentials_and_vertex_api_not_enabled_interactive_enable_success(
    mock_get_credentials_and_token,
    mock_test_vertex_connection,
    mock_console,
    mock_confirm_ask,
    mock_enable_vertex_ai_api,
    mock_get_account_from_credentials
):
    """Test API not enabled, user agrees to enable, and it succeeds."""
    mock_test_vertex_connection.return_value = (False, "api_not_enabled")

    result = verify_credentials_and_vertex(auto_approve=False)

    assert result == {"project": "test-project", "account": "test@example.com"}
    mock_confirm_ask.assert_called_once()
    mock_enable_vertex_ai_api.assert_called_once_with("test-project", None)

def test_verify_credentials_and_vertex_api_not_enabled_interactive_enable_fails(
    mock_get_credentials_and_token,
    mock_test_vertex_connection,
    mock_console,
    mock_confirm_ask,
    mock_enable_vertex_ai_api
):
    """Test API not enabled, user agrees to enable, but it fails."""
    mock_test_vertex_connection.return_value = (False, "api_not_enabled")
    mock_enable_vertex_ai_api.return_value = False

    with pytest.raises(Exception, match="Failed to enable Vertex AI API"):
        verify_credentials_and_vertex(auto_approve=False)

def test_verify_credentials_and_vertex_api_not_enabled_interactive_user_declines(
    mock_get_credentials_and_token,
    mock_test_vertex_connection,
    mock_console,
    mock_confirm_ask
):
    """Test API not enabled and user declines to enable."""
    mock_test_vertex_connection.return_value = (False, "api_not_enabled")
    mock_confirm_ask.return_value = False

    with pytest.raises(Exception, match="Vertex AI API is not enabled and user declined to enable it"):
        verify_credentials_and_vertex(auto_approve=False)

def test_verify_credentials_and_vertex_other_error(
    mock_get_credentials_and_token,
    mock_test_vertex_connection
):
    """Test other vertex connection error."""
    mock_test_vertex_connection.return_value = (False, "some other error")

    with pytest.raises(Exception, match="Vertex AI connection failed: some other error"):
        verify_credentials_and_vertex()

def test_verify_credentials_and_vertex_default_credentials_error(
    mock_get_credentials_and_token
):
    """Test google.auth DefaultCredentialsError handling."""
    mock_get_credentials_and_token.side_effect = google.auth.exceptions.DefaultCredentialsError("no creds")

    with pytest.raises(Exception, match="Looks like you are not authenticated with Google Cloud"):
        verify_credentials_and_vertex()

def test_verify_credentials_and_vertex_request_exception(
    mock_get_credentials_and_token,
    mock_test_vertex_connection
):
    """Test requests RequestException handling."""
    mock_test_vertex_connection.side_effect = requests.exceptions.RequestException("network error")

    with pytest.raises(Exception, match="Network error connecting to Vertex AI: network error"):
        verify_credentials_and_vertex()

def test_verify_credentials_and_vertex_auth_keyword_exception(
    mock_get_credentials_and_token
):
    """Test general exception containing auth keywords."""
    mock_get_credentials_and_token.side_effect = ValueError("invalid token provided")

    with pytest.raises(Exception, match="Looks like you are not authenticated with Google Cloud"):
        verify_credentials_and_vertex()

def test_verify_credentials_and_vertex_general_exception(
    mock_get_credentials_and_token
):
    """Test general exception without auth keywords."""
    mock_get_credentials_and_token.side_effect = ValueError("some generic error")

    with pytest.raises(ValueError, match="some generic error"):
        verify_credentials_and_vertex()

def test_get_account_fallback_to_gcloud(
    mock_get_credentials_and_token,
    mock_test_vertex_connection,
    mock_get_account_from_gcloud,
    mocker
):
    """Test account retrieval falls back to gcloud if credentials don't have it."""
    mocker.patch(
        "agent_starter_pack.cli.utils.gcp._get_account_from_credentials",
        return_value=None
    )

    result = verify_credentials_and_vertex(auto_approve=False)
    assert result == {"project": "test-project", "account": "gcloud@example.com"}

def test_get_account_fallback_to_unknown(
    mock_get_credentials_and_token,
    mock_test_vertex_connection,
    mocker
):
    """Test account retrieval falls back to 'Unknown account' if everything fails."""
    mocker.patch(
        "agent_starter_pack.cli.utils.gcp._get_account_from_credentials",
        return_value=None
    )
    mocker.patch(
        "agent_starter_pack.cli.utils.gcp._get_account_from_gcloud",
        return_value=None
    )

    result = verify_credentials_and_vertex(auto_approve=False)
    assert result == {"project": "test-project", "account": "Unknown account"}
