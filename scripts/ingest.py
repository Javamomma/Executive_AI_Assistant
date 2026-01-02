#!/usr/bin/env python3
"""
Ingest new content into the inbox.

This script adds new items to the inbox from:
- Command line arguments
- Standard input
- A file

It timestamps entries and preserves existing content.

Usage:
    python ingest.py "Remember to call mom"
    echo "New idea" | python ingest.py
    python ingest.py --file notes.txt
"""

import sys
import argparse
from datetime import datetime
from pathlib import Path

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
        description="Add items to your inbox",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python ingest.py "Call dentist tomorrow"
    python ingest.py "Idea 1" "Idea 2" "Idea 3"
    echo "From clipboard" | python ingest.py
    python ingest.py --file quick_notes.txt
        """
    )
    parser.add_argument(
        'items',
        nargs='*',
        help='Items to add to inbox'
    )
    parser.add_argument(
        '--file', '-f',
        type=Path,
        help='Read items from file (one per line)'
    )
    parser.add_argument(
        '--no-timestamp',
        action='store_true',
        help='Do not add timestamps to entries'
    )
    return parser.parse_args()


def get_inbox_path(config) -> Path:
    """Get the path to the inbox file."""
    vault = get_vault_path()
    inbox_rel = config.get("vault", {}).get("inbox_path", "01-Inbox/Inbox.md")
    return vault / inbox_rel


def find_quick_capture_section(content: str) -> int:
    """
    Find the position to insert new items in the inbox.

    Looks for the "Quick Capture" section and returns the position
    after the placeholder line.

    Returns:
        Position to insert, or -1 if not found.
    """
    lines = content.split('\n')
    in_quick_capture = False

    for i, line in enumerate(lines):
        if '## Quick Capture' in line:
            in_quick_capture = True
            continue
        if in_quick_capture:
            # Skip the instruction line and empty lines
            if line.strip() == '' or line.startswith('*('):
                continue
            # Found the first item line (or the dash placeholder)
            # Insert after this position
            return sum(len(l) + 1 for l in lines[:i+1])

    return -1


def format_item(item: str, add_timestamp: bool = True) -> str:
    """Format an item for the inbox."""
    item = item.strip()
    if not item:
        return ""

    if add_timestamp:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        return f"- [{timestamp}] {item}"
    else:
        return f"- {item}"


def main():
    """Main entry point."""
    args = parse_args()

    # Collect items from various sources
    items = []

    # From command line
    items.extend(args.items)

    # From file
    if args.file:
        if not args.file.exists():
            print(f"Error: File not found: {args.file}")
            sys.exit(1)
        with open(args.file, 'r', encoding='utf-8') as f:
            items.extend(line.strip() for line in f if line.strip())

    # From stdin (if not a terminal)
    if not sys.stdin.isatty():
        items.extend(line.strip() for line in sys.stdin if line.strip())

    if not items:
        print("No items to add. Use --help for usage.")
        sys.exit(0)

    # Load config
    try:
        config = load_config()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)

    logger = setup_logging(config)

    # Get inbox path
    inbox_path = get_inbox_path(config)

    if not inbox_path.exists():
        print(f"Error: Inbox not found: {inbox_path}")
        sys.exit(1)

    # Read current content
    content = read_markdown_file(inbox_path)

    # Format new items
    add_timestamp = not args.no_timestamp
    formatted_items = [format_item(item, add_timestamp) for item in items]
    formatted_items = [item for item in formatted_items if item]  # Remove empty

    if not formatted_items:
        print("No valid items to add.")
        sys.exit(0)

    # Find insertion point
    insert_pos = find_quick_capture_section(content)

    if insert_pos == -1:
        # Fallback: append at end
        new_content = content + '\n' + '\n'.join(formatted_items) + '\n'
    else:
        # Insert after Quick Capture section
        new_items_text = '\n'.join(formatted_items) + '\n'
        new_content = content[:insert_pos] + new_items_text + content[insert_pos:]

    # Write or preview
    if is_dry_run(config):
        print("DRY RUN - Would add:")
        for item in formatted_items:
            print(f"  {item}")
    else:
        write_markdown_file(inbox_path, new_content, backup=should_backup(config))
        logger.info(f"Added {len(formatted_items)} item(s) to inbox")
        append_to_log(f"Ingested {len(formatted_items)} item(s) to inbox")

        print(f"Added {len(formatted_items)} item(s) to inbox:")
        for item in formatted_items:
            print(f"  {item}")


if __name__ == "__main__":
    main()
