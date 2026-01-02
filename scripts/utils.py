"""
Shared utilities for Executive AI Assistant scripts.

This module provides common functionality used across all scripts:
- Configuration loading
- Vault path resolution
- Logging
- Safe file operations
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any
import shutil

# Only import yaml when needed to allow scripts to run without it for basic operations
_yaml = None


def get_yaml():
    """Lazy load yaml module."""
    global _yaml
    if _yaml is None:
        try:
            import yaml
            _yaml = yaml
        except ImportError:
            print("Error: pyyaml is required. Install with: pip install pyyaml")
            sys.exit(1)
    return _yaml


def get_script_dir() -> Path:
    """Get the directory containing the scripts."""
    return Path(__file__).parent.absolute()


def get_vault_path() -> Path:
    """Get the path to the Obsidian vault."""
    return get_script_dir().parent / "obsidian-vault"


def get_config_path() -> Path:
    """Get the path to the config file."""
    return get_vault_path() / ".ai" / "config.yaml"


def load_config() -> Dict[str, Any]:
    """
    Load configuration from config.yaml.

    Returns:
        Configuration dictionary.

    Raises:
        FileNotFoundError: If config file doesn't exist.
        ValueError: If config file is invalid.
    """
    yaml = get_yaml()
    config_path = get_config_path()

    if not config_path.exists():
        raise FileNotFoundError(
            f"Config file not found: {config_path}\n"
            f"Run setup.py first, then edit config.yaml with your API key."
        )

    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    if not config:
        raise ValueError(f"Config file is empty: {config_path}")

    return config


def setup_logging(config: Optional[Dict[str, Any]] = None) -> logging.Logger:
    """
    Set up logging based on configuration.

    Args:
        config: Configuration dictionary. If None, uses defaults.

    Returns:
        Configured logger instance.
    """
    logger = logging.getLogger("executive_ai")

    # Default settings
    level = "INFO"
    to_file = True
    to_console = True

    if config and "logging" in config:
        level = config["logging"].get("level", level)
        to_file = config["logging"].get("to_file", to_file)
        to_console = config["logging"].get("to_console", to_console)

    logger.setLevel(getattr(logging, level))

    # Clear existing handlers
    logger.handlers = []

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console handler
    if to_console:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handler
    if to_file:
        log_path = get_vault_path() / "90-Logs" / "script.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def read_markdown_file(path: Path) -> str:
    """
    Safely read a markdown file.

    Args:
        path: Path to the file.

    Returns:
        File contents as string.

    Raises:
        FileNotFoundError: If file doesn't exist.
    """
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def write_markdown_file(
    path: Path,
    content: str,
    backup: bool = True
) -> None:
    """
    Safely write to a markdown file.

    Args:
        path: Path to the file.
        content: Content to write.
        backup: If True, create a backup before writing.
    """
    # Create parent directories if needed
    path.parent.mkdir(parents=True, exist_ok=True)

    # Backup existing file
    if backup and path.exists():
        backup_path = path.with_suffix('.md.bak')
        shutil.copy(path, backup_path)

    # Write new content
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def append_to_log(message: str, level: str = "INFO") -> None:
    """
    Append an entry to the system log in the vault.

    Args:
        message: Log message.
        level: Log level (INFO, WARN, ERROR).
    """
    log_path = get_vault_path() / "90-Logs" / "SystemLog.md"

    if not log_path.exists():
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"- `[{timestamp}]` **[{level}]** {message}\n"

    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(entry)


def is_dry_run(config: Dict[str, Any]) -> bool:
    """Check if dry run mode is enabled."""
    return config.get("safety", {}).get("dry_run", False)


def should_backup(config: Dict[str, Any]) -> bool:
    """Check if backup before modify is enabled."""
    return config.get("safety", {}).get("backup_before_modify", True)
