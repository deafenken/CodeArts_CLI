"""
Unit tests for CodeArts CLI configuration
"""

import pytest
import json
import tempfile
from pathlib import Path

from codearts_cli.config import Config, ConfigManager
from codearts_cli.exceptions import ConfigurationError


def test_config_creation():
    """Test creating a configuration object."""
    config = Config(
        api_endpoint="https://api.test.com",
        api_key="test_key",
        api_secret="test_secret",
    )

    assert config.api_endpoint == "https://api.test.com"
    assert config.api_key == "test_key"
    assert config.api_secret == "test_secret"


def test_config_defaults():
    """Test configuration default values."""
    config = Config()

    assert config.api_endpoint == "https://api.codearts.example.com"
    assert config.api_key is None
    assert config.api_secret is None
    assert config.timeout == 30
    assert config.verify_ssl is True
    assert config.output_format == "json"
    assert config.log_level == "INFO"


def test_config_validation_invalid_url():
    """Test configuration validation with invalid URL."""
    with pytest.raises(ConfigurationError) as exc_info:
        Config(api_endpoint="invalid_url")

    assert "API endpoint" in str(exc_info.value)


def test_config_validation_invalid_output_format():
    """Test configuration validation with invalid output format."""
    with pytest.raises(ConfigurationError) as exc_info:
        Config(output_format="invalid")

    assert "Output format" in str(exc_info.value)


def test_config_validation_invalid_log_level():
    """Test configuration validation with invalid log level."""
    with pytest.raises(ConfigurationError) as exc_info:
        Config(log_level="INVALID")

    assert "log level" in str(exc_info.value).lower()


def test_config_to_dict():
    """Test converting configuration to dictionary."""
    config = Config(
        api_endpoint="https://api.test.com",
        api_key="test_key",
    )

    config_dict = config.to_dict()

    assert isinstance(config_dict, dict)
    assert config_dict["api_endpoint"] == "https://api.test.com"
    assert config_dict["api_key"] == "test_key"


def test_config_from_dict():
    """Test creating configuration from dictionary."""
    data = {
        "api_endpoint": "https://api.test.com",
        "api_key": "test_key",
        "timeout": 60,
    }

    config = Config.from_dict(data)

    assert config.api_endpoint == "https://api.test.com"
    assert config.api_key == "test_key"
    assert config.timeout == 60


def test_config_manager_initialization():
    """Test ConfigManager initialization."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        manager = ConfigManager(config_dir)

        assert manager.config_dir == config_dir
        assert config_dir.exists()


def test_config_manager_load_empty():
    """Test loading configuration when no config exists."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        manager = ConfigManager(config_dir)

        config = manager.load_config()

        assert config.api_endpoint == "https://api.codearts.example.com"


def test_config_manager_save_and_load():
    """Test saving and loading configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        manager = ConfigManager(config_dir)

        # Save configuration
        config = Config(
            api_endpoint="https://api.test.com",
            api_key="test_key",
        )
        manager.save_config(config)

        # Load configuration
        loaded_config = manager.load_config()

        assert loaded_config.api_endpoint == "https://api.test.com"
        assert loaded_config.api_key == "test_key"


def test_config_manager_update():
    """Test updating configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        manager = ConfigManager(config_dir)

        # Initial save
        config = Config(api_endpoint="https://api.test.com")
        manager.save_config(config)

        # Update
        updated_config = manager.update_config({"api_key": "new_key"})

        assert updated_config.api_key == "new_key"
        assert updated_config.api_endpoint == "https://api.test.com"


def test_config_manager_clear():
    """Test clearing configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        manager = ConfigManager(config_dir)

        # Save configuration
        config = Config(api_endpoint="https://api.test.com")
        manager.save_config(config)

        # Clear configuration
        manager.clear_config()

        assert not manager.config_file.exists()


def test_config_manager_env_variables():
    """Test loading configuration from environment variables."""
    import os

    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        manager = ConfigManager(config_dir)

        # Set environment variables
        os.environ["CODEARTS_API_ENDPOINT"] = "https://api.env.com"
        os.environ["CODEARTS_API_KEY"] = "env_key"
        os.environ["CODEARTS_TIMEOUT"] = "60"
        os.environ["CODEARTS_VERIFY_SSL"] = "false"

        try:
            config = manager.load_config()

            assert config.api_endpoint == "https://api.env.com"
            assert config.api_key == "env_key"
            assert config.timeout == 60
            assert config.verify_ssl is False
        finally:
            # Clean up environment variables
            del os.environ["CODEARTS_API_ENDPOINT"]
            del os.environ["CODEARTS_API_KEY"]
            del os.environ["CODEARTS_TIMEOUT"]
            del os.environ["CODEARTS_VERIFY_SSL"]


def test_config_manager_env_file():
    """Test loading configuration from .env file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        manager = ConfigManager(config_dir)

        # Create .env file
        env_file = manager.env_file
        env_file.write_text(
            "CODEARTS_API_ENDPOINT=https://api.file.com\n"
            "CODEARTS_API_KEY=file_key\n"
        )

        config = manager.load_config()

        assert config.api_endpoint == "https://api.file.com"
        assert config.api_key == "file_key"


def test_config_file_overrides_env():
    """Test that config file values override environment variables."""
    import os

    with tempfile.TemporaryDirectory() as tmpdir:
        config_dir = Path(tmpdir)
        manager = ConfigManager(config_dir)

        # Set environment variable
        os.environ["CODEARTS_API_KEY"] = "env_key"

        try:
            # Save config file with different value
            config = Config(
                api_endpoint="https://api.test.com",
                api_key="file_key",
            )
            manager.save_config(config)

            # Load configuration
            loaded_config = manager.load_config()

            # File value should override env variable
            assert loaded_config.api_key == "file_key"
        finally:
            del os.environ["CODEARTS_API_KEY"]
