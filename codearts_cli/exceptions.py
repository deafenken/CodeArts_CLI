"""
CodeArts CLI Exceptions

Custom exceptions for the CodeArts CLI tool.
"""


class CodeArtsError(Exception):
    """Base exception for all CodeArts CLI errors."""

    pass


class AuthenticationError(CodeArtsError):
    """Raised when authentication fails."""

    pass


class APIError(CodeArtsError):
    """Raised when an API request fails."""

    def __init__(self, message: str, status_code: int = None, response: dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class ConfigurationError(CodeArtsError):
    """Raised when there is a configuration error."""

    pass


class ResourceNotFoundError(CodeArtsError):
    """Raised when a requested resource is not found."""

    pass


class ValidationError(CodeArtsError):
    """Raised when input validation fails."""

    pass


class RateLimitError(CodeArtsError):
    """Raised when API rate limit is exceeded."""

    def __init__(self, message: str, retry_after: int = None):
        super().__init__(message)
        self.retry_after = retry_after
