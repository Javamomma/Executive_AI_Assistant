#!/usr/bin/env python3
"""
Summarize inbox items using AI.

This script:
1. Reads the current inbox
2. Uses OpenAI to categorize and summarize items
3. Presents suggestions (does not auto-modify)

The goal is to help you process your inbox faster, not to replace your judgment.

Usage:
    python summarize.py
    python summarize.py --apply  # Actually modify the inbox (use with caution)
"""

import sys
import argparse
from pathlib import Path
from typing import List, Tuple

# Add parent directory for imports
sys.path.insert(0, str(Path(__file__).parent))

from utils import (
    get_vault_path,
    load_config,
    setup_logging,
    read_markdown_file,
    write_markdown_file,
    append_to_log,
    is_dry_run,
    should_backup,
)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="AI-assisted inbox summarization"
    )
    parser.add_argument(
        '--apply',
        action='store_true',
        help='Apply changes to inbox (default: preview only)'
    )
    return parser.parse_args()


def get_openai_client(config):
    """Initialize OpenAI client with config."""
    try:
        from openai import OpenAI
    except ImportError:
        print("Error: openai package required. Install with: pip install openai")
        sys.exit(1)

    api_key = config.get("openai", {}).get("api_key")
    if not api_key or api_key == "your-api-key-here":
        print("Error: OpenAI API key not configured.")
        print("Edit obsidian-vault/.ai/config.yaml and add your API key.")
        sys.exit(1)

    return OpenAI(api_key=api_key)


def extract_inbox_items(content: str) -> Tuple[str, List[str], str]:
    """
    Extract items from inbox content.

    Returns:
        Tuple of (before_items, items, after_items)
    """
    lines = content.split('\n')
    items = []
    before_lines = []
    after_lines = []

    in_quick_capture = False
    past_items = False

    for line in lines:
        if '## Quick Capture' in line:
            in_quick_capture = True
            before_lines.append(line)
            continue

        if in_quick_capture and not past_items:
            if line.startswith('- ') and line.strip() != '-':
                items.append(line)
                continue
            elif line.startswith('## ') or line.startswith('---'):
                past_items = True
                after_lines.append(line)
                continue
            elif line.strip() == '-' or line.strip() == '' or line.startswith('*('):
                before_lines.append(line)
                continue

        if past_items or not in_quick_capture:
            if in_quick_capture:
                after_lines.append(line)
            else:
                before_lines.append(line)

    return '\n'.join(before_lines), items, '\n'.join(after_lines)


def summarize_items(client, config, items: List[str]) -> str:
    """Use AI to summarize and categorize inbox items."""
    if not items:
        return "No items to summarize."

    model = config.get("openai", {}).get("model", "gpt-4o-mini")

    items_text = '\n'.join(items)

    prompt = f"""You are helping someone process their inbox. Here are their captured items:

{items_text}

Please analyze these items and provide:
1. A brief summary of the themes/categories you see
2. Suggested groupings of related items
3. Any items that seem urgent or time-sensitive
4. Any items that could be deleted (vague, duplicate, or no longer relevant)

Be concise. Format for easy reading. Do not be preachy or give productivity advice - just analyze what's there."""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant that helps organize tasks and notes. Be concise and practical."
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error calling OpenAI: {e}"


def main():
    """Main entry point."""
    args = parse_args()

    # Load config
    try:
        config = load_config()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)

    logger = setup_logging(config)

    # Check if summarization is enabled
    if not config.get("scripts", {}).get("summarize", {}).get("enabled", True):
        print("Summarization is disabled in config.")
        sys.exit(0)

    # Get inbox path
    vault = get_vault_path()
    inbox_rel = config.get("vault", {}).get("inbox_path", "01-Inbox/Inbox.md")
    inbox_path = vault / inbox_rel

    if not inbox_path.exists():
        print(f"Error: Inbox not found: {inbox_path}")
        sys.exit(1)

    # Read and parse inbox
    content = read_markdown_file(inbox_path)
    before, items, after = extract_inbox_items(content)

    min_lines = config.get("scripts", {}).get("summarize", {}).get("min_lines", 10)

    if len(items) < min_lines:
        print(f"Inbox has {len(items)} items (minimum {min_lines} for summarization).")
        print("Add more items or lower min_lines in config.")
        sys.exit(0)

    print(f"Found {len(items)} items in inbox.")
    print()

    # Get AI summary
    print("Analyzing with AI...")
    client = get_openai_client(config)
    summary = summarize_items(client, config, items)

    print()
    print("=" * 50)
    print("INBOX ANALYSIS")
    print("=" * 50)
    print()
    print(summary)
    print()
    print("=" * 50)

    # Log the action
    logger.info(f"Summarized {len(items)} inbox items")
    append_to_log(f"AI summarized {len(items)} inbox items")

    if not args.apply:
        print()
        print("This was a preview. Use --apply to make changes.")
        print("(Note: This script currently only provides analysis, not auto-modification)")


if __name__ == "__main__":
    main()
