"""
CodeArts CLI Configuration Management

Handles configuration loading, saving, and validation.
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, Any
from dataclasses import dataclass, asdict
from dotenv import load_dotenv

from codearts_cli.exceptions import ConfigurationError


@dataclass
class Config:
    """Configuration data class for CodeArts CLI."""

    api_endpoint: str = "https://api.codearts.example.com"
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    project_id: Optional[str] = None
    timeout: int = 30
    verify_ssl: bool = True
    output_format: str = "json"
    log_level: str = "INFO"
    # Agent/AI configuration
    agent_api_key: Optional[str] = None
    agent_api_endpoint: str = "https://api.codearts.example.com/agent"
    agent_model: str = "codearts-agent-v1"
    agent_use_openai_format: bool = False

    def __post_init__(self):
        """Validate configuration after initialization."""
        self.validate()

    def validate(self) -> None:
        """Validate configuration values."""
        if not self.api_endpoint:
            raise ConfigurationError("API endpoint is required")

        if self.api_endpoint and not self.api_endpoint.startswith(("http://", "https://")):
            raise ConfigurationError("API endpoint must start with http:// or https://")

        if self.output_format not in ["json", "yaml", "table"]:
            raise ConfigurationError("Output format must be json, yaml, or table")

        if self.log_level not in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
            raise ConfigurationError("Invalid log level")

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Config":
        """Create configuration from dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


class ConfigManager:
    """Manages configuration loading and saving."""

    DEFAULT_CONFIG_DIR = Path.home() / ".codearts"
    CONFIG_FILE = DEFAULT_CONFIG_DIR / "config.json"
    ENV_FILE = DEFAULT_CONFIG_DIR / ".env"

    def __init__(self, config_dir: Path = None):
        """Initialize configuration manager.

        Args:
            config_dir: Custom configuration directory path
        """
        self.config_dir = config_dir or self.DEFAULT_CONFIG_DIR
        self.config_file = self.config_dir / "config.json"
        self.env_file = self.config_dir / ".env"
        self._ensure_config_dir()

    def _ensure_config_dir(self) -> None:
        """Ensure configuration directory exists."""
        self.config_dir.mkdir(parents=True, exist_ok=True)

    def load_config(self) -> Config:
        """Load configuration from files and environment variables.

        Returns:
            Config object with loaded settings
        """
        config_data = {}

        # Load from environment file
        if self.env_file.exists():
            load_dotenv(self.env_file)

        # Load from environment variables
        env_mapping = {
            "CODEARTS_API_ENDPOINT": "api_endpoint",
            "CODEARTS_API_KEY": "api_key",
            "CODEARTS_API_SECRET": "api_secret",
            "CODEARTS_ACCESS_TOKEN": "access_token",
            "CODEARTS_REFRESH_TOKEN": "refresh_token",
            "CODEARTS_PROJECT_ID": "project_id",
            "CODEARTS_TIMEOUT": "timeout",
            "CODEARTS_VERIFY_SSL": "verify_ssl",
            "CODEARTS_OUTPUT_FORMAT": "output_format",
            "CODEARTS_LOG_LEVEL": "log_level",
            "CODEARTS_AGENT_API_KEY": "agent_api_key",
            "CODEARTS_AGENT_API_ENDPOINT": "agent_api_endpoint",
            "CODEARTS_AGENT_MODEL": "agent_model",
            "CODEARTS_AGENT_USE_OPENAI_FORMAT": "agent_use_openai_format",
        }

        for env_var, config_key in env_mapping.items():
            value = os.getenv(env_var)
            if value is not None:
                # Convert string values to appropriate types
                if config_key in ["timeout"]:
                    config_data[config_key] = int(value)
                elif config_key in ["verify_ssl", "agent_use_openai_format"]:
                    config_data[config_key] = value.lower() in ("true", "1", "yes")
                else:
                    config_data[config_key] = value

        # Load from config file (overrides env vars)
        if self.config_file.exists():
            with open(self.config_file, "r", encoding="utf-8") as f:
                file_config = json.load(f)
                config_data.update(file_config)

        return Config(**config_data)

    def save_config(self, config: Config) -> None:
        """Save configuration to file.

        Args:
            config: Config object to save
        """
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(config.to_dict(), f, indent=2)

    def update_config(self, updates: Dict[str, Any]) -> Config:
        """Update configuration with new values.

        Args:
            updates: Dictionary of configuration updates

        Returns:
            Updated Config object
        """
        config = self.load_config()
        config_dict = config.to_dict()
        config_dict.update(updates)
        new_config = Config.from_dict(config_dict)
        self.save_config(new_config)
        return new_config

    def clear_config(self) -> None:
        """Clear all configuration."""
        if self.config_file.exists():
            self.config_file.unlink()
        if self.env_file.exists():
            self.env_file.unlink()

    def get_config_dir(self) -> Path:
        """Get configuration directory path."""
        return self.config_dir
