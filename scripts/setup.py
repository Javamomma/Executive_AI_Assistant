#!/usr/bin/env python3
"""
Setup script for Executive AI Assistant.

This script:
1. Verifies Python version
2. Checks for required dependencies
3. Validates vault structure
4. Creates config file from template if needed

Run this once after cloning the repository.
"""

import sys
import os
from pathlib import Path
import shutil

# Minimum Python version required
MIN_PYTHON = (3, 8)


def check_python_version():
    """Ensure we're running a supported Python version."""
    if sys.version_info < MIN_PYTHON:
        print(f"Error: Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or higher required.")
        print(f"You have: Python {sys.version_info.major}.{sys.version_info.minor}")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")


def check_dependencies():
    """Check if required packages are installed."""
    required = {
        'yaml': 'pyyaml',
        'openai': 'openai',
    }

    missing = []
    for module, package in required.items():
        try:
            __import__(module)
            print(f"✓ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"✗ {package} missing")

    if missing:
        print(f"\nInstall missing packages with:")
        print(f"  pip install {' '.join(missing)}")
        print(f"\nOr install all requirements:")
        print(f"  pip install -r requirements.txt")
        return False
    return True


def get_vault_path():
    """Determine the vault path relative to this script."""
    script_dir = Path(__file__).parent.absolute()
    vault_path = script_dir.parent / "obsidian-vault"
    return vault_path


def validate_vault_structure():
    """Check that the vault has the expected structure."""
    vault = get_vault_path()

    if not vault.exists():
        print(f"✗ Vault not found at: {vault}")
        return False

    print(f"✓ Vault found at: {vault}")

    required_paths = [
        "00-System",
        "01-Inbox/Inbox.md",
        "02-Memory/LongTermMemory.md",
        "03-Reviews/Daily",
        "04-Goals",
        ".ai",
    ]

    all_present = True
    for path in required_paths:
        full_path = vault / path
        if full_path.exists():
            print(f"  ✓ {path}")
        else:
            print(f"  ✗ {path} (missing)")
            all_present = False

    return all_present


def setup_config():
    """Create config.yaml from template if it doesn't exist."""
    vault = get_vault_path()
    config_path = vault / ".ai" / "config.yaml"
    template_path = vault / ".ai" / "config.example.yaml"

    if config_path.exists():
        print(f"✓ Config file exists: {config_path}")
        return True

    if not template_path.exists():
        print(f"✗ Config template missing: {template_path}")
        return False

    shutil.copy(template_path, config_path)
    print(f"✓ Created config file: {config_path}")
    print(f"  → Edit this file to add your OpenAI API key")
    return True


def main():
    """Run all setup checks."""
    print("=" * 50)
    print("Executive AI Assistant Setup")
    print("=" * 50)
    print()

    # Check Python version
    print("Checking Python version...")
    check_python_version()
    print()

    # Check dependencies
    print("Checking dependencies...")
    deps_ok = check_dependencies()
    print()

    # Validate vault
    print("Validating vault structure...")
    vault_ok = validate_vault_structure()
    print()

    # Setup config
    print("Setting up configuration...")
    config_ok = setup_config()
    print()

    # Summary
    print("=" * 50)
    if deps_ok and vault_ok and config_ok:
        print("Setup complete! ✓")
        print()
        print("Next steps:")
        print("1. Edit obsidian-vault/.ai/config.yaml")
        print("   - Add your OpenAI API key")
        print("   - Adjust settings as needed")
        print()
        print("2. Open obsidian-vault in Obsidian")
        print()
        print("3. Start with 01-Inbox/Inbox.md")
    else:
        print("Setup incomplete. Please fix the issues above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
