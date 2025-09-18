"""
MODR UI Utilities
Common utilities for CLI and GUI interfaces
"""

import datetime
from pathlib import Path
from typing import Optional, Dict, Any

from rich.console import Console


def save_report(content: str, filename: Optional[str] = None, reports_dir: Path = None) -> str:
    """
    Save a research report to a file.
    
    Args:
        content: Report content to save
        filename: Optional filename, auto-generated if not provided
        reports_dir: Directory to save reports in
    
    Returns:
        Path to the saved file
    """
    if reports_dir is None:
        reports_dir = Path("reports")
    
    # Ensure reports directory exists
    reports_dir.mkdir(exist_ok=True)
    
    # Generate filename if not provided
    if not filename:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"modr_report_{timestamp}.md"
    
    # Handle case where filename is provided as absolute path
    if Path(filename).is_absolute():
        file_path = Path(filename)
    else:
        file_path = reports_dir / filename
    
    # Ensure the file has an extension
    if not file_path.suffix:
        file_path = file_path.with_suffix('.md')
    
    # Save the file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return str(file_path)


def display_validation_results(validation: Dict[str, Any], console: Console):
    """
    Display configuration validation results.
    
    Args:
        validation: Validation results dictionary
        console: Rich console instance for output
    """
    if validation['errors']:
        console.print("\n[red]❌ Configuration Errors:[/red]")
        for error in validation['errors']:
            console.print(f"  • {error}")
    
    if validation['warnings']:
        console.print("\n[yellow]⚠️  Configuration Warnings:[/yellow]")
        for warning in validation['warnings']:
            console.print(f"  • {warning}")
    
    if not validation['valid']:
        console.print("\n[red]Please fix the configuration errors before proceeding.[/red]")
        console.print("Check your .env file and ensure all required API keys are set.")


def format_timestamp(timestamp: Optional[datetime.datetime] = None) -> str:
    """
    Format a timestamp for display.
    
    Args:
        timestamp: Timestamp to format, uses current time if None
    
    Returns:
        Formatted timestamp string
    """
    if timestamp is None:
        timestamp = datetime.datetime.now()
    
    return timestamp.strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to a maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length before truncation
        suffix: Suffix to add when truncating
    
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing/replacing invalid characters.
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename
    """
    import re
    
    # Replace invalid characters with underscores
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove multiple consecutive underscores
    sanitized = re.sub(r'_{2,}', '_', sanitized)
    
    # Strip leading/trailing underscores and spaces
    sanitized = sanitized.strip('_ ')
    
    return sanitized


def get_file_size_string(file_path: Path) -> str:
    """
    Get a human-readable file size string.
    
    Args:
        file_path: Path to the file
    
    Returns:
        Human-readable file size
    """
    try:
        size_bytes = file_path.stat().st_size
        
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
    except (OSError, FileNotFoundError):
        return "Unknown size"


def extract_summary_from_report(report: str, max_length: int = 200) -> str:
    """
    Extract a summary from a research report.
    
    Args:
        report: Full research report
        max_length: Maximum length of summary
    
    Returns:
        Report summary
    """
    # Try to find the executive summary section
    lines = report.split('\n')
    summary_lines = []
    in_summary = False
    
    for line in lines:
        if 'executive summary' in line.lower() or 'summary' in line.lower():
            in_summary = True
            continue
        elif in_summary and line.startswith('#'):
            # Hit another section, stop
            break
        elif in_summary and line.strip():
            summary_lines.append(line.strip())
    
    # If we found a summary section, use it
    if summary_lines:
        summary = ' '.join(summary_lines)
        return truncate_text(summary, max_length)
    
    # Otherwise, use the first paragraph
    for line in lines:
        if line.strip() and not line.startswith('#'):
            return truncate_text(line.strip(), max_length)
    
    # Fallback to first non-empty line
    for line in lines:
        if line.strip():
            return truncate_text(line.strip(), max_length)
    
    return "No summary available"
