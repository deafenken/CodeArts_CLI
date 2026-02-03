"""
CodeArts CLI - Command line interface for CodeArts platform

A powerful CLI tool for interacting with CodeArts platform APIs.
"""

__version__ = "1.0.0"
__author__ = "CodeArts Team"
__email__ = "codearts@example.com"

from codearts_cli.client import CodeArtsClient
from codearts_cli.config import Config
from codearts_cli.exceptions import (
    CodeArtsError,
    AuthenticationError,
    APIError,
    ConfigurationError,
)

__all__ = [
    "CodeArtsClient",
    "Config",
    "CodeArtsError",
    "AuthenticationError",
    "APIError",
    "ConfigurationError",
]
