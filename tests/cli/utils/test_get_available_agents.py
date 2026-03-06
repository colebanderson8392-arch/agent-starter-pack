import pytest
from unittest.mock import patch, MagicMock
from agent_starter_pack.cli.utils.template import get_available_agents, _get_raw_agent_configs

def test_get_available_agents_structure():
    """Test that get_available_agents returns the expected structure."""
    agents = get_available_agents()
    assert isinstance(agents, dict)
    if agents:
        first_key = min(agents.keys())
        assert first_key == 1
        assert "name" in agents[first_key]
        assert "description" in agents[first_key]

def test_get_available_agents_caching():
    """Test that _get_raw_agent_configs is actually caching."""
    # Clear the cache first to ensure a clean state
    _get_raw_agent_configs.cache_clear()

    with patch("pathlib.Path.iterdir") as mock_iterdir:
        # Mock iterdir to return an empty list
        mock_iterdir.return_value = []

        # First call should call iterdir
        _get_raw_agent_configs()
        assert mock_iterdir.call_count == 1

        # Second call should use cache and NOT call iterdir
        _get_raw_agent_configs()
        assert mock_iterdir.call_count == 1

def test_get_available_agents_filtering():
    """Test that filtering by deployment_target works with the cache."""
    # We'll mock the raw configs to have controlled test data
    mock_configs = [
        {
            "_agent_name": "agent1",
            "description": "desc1",
            "settings": {"deployment_targets": ["cloud_run"]}
        },
        {
            "_agent_name": "agent2",
            "description": "desc2",
            "settings": {"deployment_targets": ["agent_engine"]}
        }
    ]

    with patch("agent_starter_pack.cli.utils.template._get_raw_agent_configs", return_value=mock_configs):
        agents_cloud_run = get_available_agents(deployment_target="cloud_run")
        assert len(agents_cloud_run) == 1
        assert agents_cloud_run[1]["name"] == "agent1"

        agents_agent_engine = get_available_agents(deployment_target="agent_engine")
        assert len(agents_agent_engine) == 1
        assert agents_agent_engine[1]["name"] == "agent2"
