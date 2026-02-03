"""
CodeArts CLI Utilities

Helper functions for formatting, output, and common operations.
"""

import json
import yaml
from typing import Any, Dict, List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.text import Text


console = Console()
stderr_console = Console(stderr=True)


def print_output(data: Any, output_format: str = "json") -> None:
    """Print output in specified format.

    Args:
        data: Data to output
        output_format: Output format (json, yaml, table)
    """
    if output_format == "json":
        console.print_json(json.dumps(data, indent=2, ensure_ascii=False))
    elif output_format == "yaml":
        yaml_str = yaml.dump(data, default_flow_style=False, allow_unicode=True)
        console.print(yaml_str)
    elif output_format == "table":
        print_table(data)
    else:
        console.print(data)


def print_table(data: List[Dict[str, Any]]) -> None:
    """Print data as a formatted table.

    Args:
        data: List of dictionaries to display
    """
    if not data:
        console.print("[yellow]No data to display[/yellow]")
        return

    # Get all keys from the first item
    keys = list(data[0].keys())

    # Create table
    table = Table(show_header=True, header_style="bold magenta")

    # Add columns
    for key in keys:
        table.add_column(key.replace("_", " ").title())

    # Add rows
    for item in data:
        row = []
        for key in keys:
            value = item.get(key, "")
            if isinstance(value, dict):
                value = json.dumps(value)
            elif value is None:
                value = ""
            row.append(str(value))
        table.add_row(*row)

    console.print(table)


def print_success(message: str) -> None:
    """Print success message.

    Args:
        message: Success message
    """
    console.print(f"[green]✓ {message}[/green]")


def print_error(message: str) -> None:
    """Print error message.

    Args:
        message: Error message
    """
    stderr_console.print(f"[red]✗ {message}[/red]")


def print_warning(message: str) -> None:
    """Print warning message.

    Args:
        message: Warning message
    """
    console.print(f"[yellow]⚠ {message}[/yellow]")


def print_info(message: str) -> None:
    """Print info message.

    Args:
        message: Info message
    """
    console.print(f"[blue]ℹ {message}[/blue]")


def print_panel(content: str, title: str = "", style: str = "blue") -> None:
    """Print content in a panel.

    Args:
        content: Content to display
        title: Panel title
        style: Panel style
    """
    panel = Panel(content, title=title, style=style)
    console.print(panel)


def print_json(data: Any) -> None:
    """Print formatted JSON.

    Args:
        data: Data to print as JSON
    """
    console.print_json(json.dumps(data, indent=2, ensure_ascii=False))


def print_yaml(data: Any) -> None:
    """Print formatted YAML.

    Args:
        data: Data to print as YAML
    """
    yaml_str = yaml.dump(data, default_flow_style=False, allow_unicode=True)
    console.print(yaml_str)


def print_code(code: str, language: str = "python") -> None:
    """Print code with syntax highlighting.

    Args:
        code: Code to display
        language: Programming language
    """
    syntax = Syntax(code, language, theme="monokai", line_numbers=True)
    console.print(syntax)


def confirm_action(message: str, default: bool = False) -> bool:
    """Ask user for confirmation.

    Args:
        message: Confirmation message
        default: Default value

    Returns:
        True if confirmed, False otherwise
    """
    from rich.prompt import Confirm

    return Confirm.ask(message, default=default)


def prompt_input(message: str, default: str = None, password: bool = False) -> str:
    """Prompt user for input.

    Args:
        message: Prompt message
        default: Default value
        password: Whether input is a password

    Returns:
        User input
    """
    from rich.prompt import Prompt

    if password:
        from rich.prompt import Prompt as PasswordPrompt
        return PasswordPrompt.ask(message, password=True)

    return Prompt.ask(message, default=default)


def format_timestamp(timestamp: str) -> str:
    """Format timestamp for display.

    Args:
        timestamp: ISO timestamp string

    Returns:
        Formatted timestamp string
    """
    from datetime import datetime

    try:
        dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return timestamp


def format_duration(seconds: int) -> str:
    """Format duration in seconds to human-readable format.

    Args:
        seconds: Duration in seconds

    Returns:
        Formatted duration string
    """
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes}m {secs}s"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}h {minutes}m"


def truncate_string(text: str, max_length: int = 50) -> str:
    """Truncate string to maximum length.

    Args:
        text: String to truncate
        max_length: Maximum length

    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def get_spinner(message: str = "Loading..."):
    """Get a spinner for async operations.

    Args:
        message: Spinner message

    Returns:
        Progress context manager
    """
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    )


def parse_filter_args(filters: List[str]) -> Dict[str, str]:
    """Parse filter arguments from command line.

    Args:
        filters: List of filter strings (e.g., ["status=active", "name=test"])

    Returns:
        Dictionary of filters
    """
    result = {}
    for f in filters:
        if "=" in f:
            key, value = f.split("=", 1)
            result[key] = value
    return result


def validate_required_fields(data: Dict[str, Any], required: List[str]) -> None:
    """Validate that required fields are present.

    Args:
        data: Data dictionary
        required: List of required field names

    Raises:
        ValueError: If required fields are missing
    """
    missing = [field for field in required if field not in data or not data[field]]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file system usage.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    import re

    # Remove invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)

    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip('. ')

    # Ensure filename is not empty
    if not sanitized:
        sanitized = "unnamed"

    return sanitized


def get_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted size string
    """
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """Merge multiple dictionaries.

    Args:
        *dicts: Dictionaries to merge

    Returns:
        Merged dictionary
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result


def is_valid_url(url: str) -> bool:
    """Check if URL is valid.

    Args:
        url: URL to validate

    Returns:
        True if valid, False otherwise
    """
    import re

    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )
    return url_pattern.match(url) is not None
