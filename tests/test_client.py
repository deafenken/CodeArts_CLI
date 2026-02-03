"""
Unit tests for CodeArts CLI client
"""

import pytest
from unittest.mock import Mock, patch

from codearts_cli.client import CodeArtsClient
from codearts_cli.config import Config
from codearts_cli.exceptions import AuthenticationError, APIError


@pytest.fixture
def mock_config():
    """Create a mock configuration."""
    return Config(
        api_endpoint="https://api.test.com",
        api_key="test_key",
        api_secret="test_secret",
        access_token="test_token",
    )


@pytest.fixture
def client(mock_config):
    """Create a CodeArts client with mock config."""
    return CodeArtsClient(mock_config)


def test_client_initialization(mock_config):
    """Test client initialization."""
    client = CodeArtsClient(mock_config)
    assert client.config == mock_config
    assert client._client is None


def test_client_property(client, mock_config):
    """Test client property creates HTTP client."""
    http_client = client.client
    assert http_client is not None
    assert http_client.base_url == mock_config.api_endpoint


def test_get_default_headers(client):
    """Test default headers generation."""
    client.config.access_token = "test_token"
    headers = client._get_default_headers()

    assert "Content-Type" in headers
    assert headers["Content-Type"] == "application/json"
    assert "Authorization" in headers
    assert headers["Authorization"] == "Bearer test_token"


def test_authenticate_success(client):
    """Test successful authentication."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "access_token": "new_token",
        "refresh_token": "new_refresh_token",
        "expires_in": 3600
    }

    with patch.object(client.client, 'post', return_value=mock_response):
        result = client.authenticate()

    assert result["access_token"] == "new_token"
    assert result["refresh_token"] == "new_refresh_token"
    assert client.config.access_token == "new_token"


def test_authenticate_failure(client):
    """Test authentication failure."""
    mock_response = Mock()
    mock_response.status_code = 401
    mock_response.json.return_value = {"message": "Invalid credentials"}

    with patch.object(client.client, 'post', return_value=mock_response):
        with pytest.raises(AuthenticationError):
            client.authenticate()


def test_list_projects(client):
    """Test listing projects."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "items": [
            {"id": "1", "name": "Project 1"},
            {"id": "2", "name": "Project 2"}
        ]
    }

    with patch.object(client.client, 'get', return_value=mock_response):
        projects = client.list_projects()

    assert len(projects) == 2
    assert projects[0]["name"] == "Project 1"


def test_create_project(client):
    """Test creating a project."""
    mock_response = Mock()
    mock_response.status_code = 201
    mock_response.json.return_value = {
        "id": "123",
        "name": "New Project",
        "description": "Test project"
    }

    with patch.object(client.client, 'post', return_value=mock_response):
        project = client.create_project("New Project", "Test project")

    assert project["id"] == "123"
    assert project["name"] == "New Project"


def test_get_project(client):
    """Test getting project details."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": "123",
        "name": "Test Project",
        "description": "A test project"
    }

    with patch.object(client.client, 'get', return_value=mock_response):
        project = client.get_project("123")

    assert project["id"] == "123"
    assert project["name"] == "Test Project"


def test_delete_project(client):
    """Test deleting a project."""
    mock_response = Mock()
    mock_response.status_code = 204

    with patch.object(client.client, 'delete', return_value=mock_response):
        client.delete_project("123")

    # Should not raise an exception


def test_list_pipelines(client):
    """Test listing pipelines."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "items": [
            {"id": "1", "name": "Pipeline 1"},
            {"id": "2", "name": "Pipeline 2"}
        ]
    }

    with patch.object(client.client, 'get', return_value=mock_response):
        pipelines = client.list_pipelines()

    assert len(pipelines) == 2


def test_run_pipeline(client):
    """Test running a pipeline."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "run_id": "run_123",
        "pipeline_id": "pipeline_123",
        "status": "running"
    }

    with patch.object(client.client, 'post', return_value=mock_response):
        result = client.run_pipeline("pipeline_123")

    assert result["run_id"] == "run_123"
    assert result["status"] == "running"


def test_api_error_handling(client):
    """Test API error handling."""
    mock_response = Mock()
    mock_response.status_code = 400
    mock_response.json.return_value = {"message": "Bad request"}

    with patch.object(client.client, 'get', return_value=mock_response):
        with pytest.raises(APIError) as exc_info:
            client.list_projects()

    assert exc_info.value.status_code == 400


def test_client_context_manager(client):
    """Test client as context manager."""
    with client:
        assert client._client is not None

    # Client should be closed after exiting context
    assert client._client is None
