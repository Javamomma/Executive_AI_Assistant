#!/usr/bin/env python3
"""
Detect patterns in your notes using AI.

This script analyzes your recent notes, reviews, and inbox items
to identify recurring patterns in your work, energy, and behavior.

Patterns are suggestions only - you decide which to keep.

Usage:
    python detect_patterns.py
    python detect_patterns.py --days 60  # Look back 60 days
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import List

# Add parent directory for imports
sys.path.insert(0, str(Path(__file__).parent))

from utils import (
    get_vault_path,
    load_config,
    setup_logging,
    read_markdown_file,
    append_to_log,
)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="AI-assisted pattern detection"
    )
    parser.add_argument(
        '--days',
        type=int,
        default=30,
        help='Number of days to look back (default: 30)'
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


def collect_recent_notes(vault: Path, days: int) -> List[dict]:
    """
    Collect notes modified within the specified number of days.

    Returns a list of dicts with 'path', 'name', and 'content'.
    """
    cutoff = datetime.now() - timedelta(days=days)
    notes = []

    # Directories to scan
    scan_dirs = [
        "01-Inbox",
        "02-Memory",
        "03-Reviews/Daily",
        "03-Reviews/Weekly",
        "04-Goals",
    ]

    for dir_rel in scan_dirs:
        dir_path = vault / dir_rel
        if not dir_path.exists():
            continue

        for md_file in dir_path.glob("**/*.md"):
            # Skip templates
            if "Template" in md_file.name:
                continue

            # Check modification time
            mtime = datetime.fromtimestamp(md_file.stat().st_mtime)
            if mtime < cutoff:
                continue

            try:
                content = read_markdown_file(md_file)
                # Skip very short files
                if len(content) < 100:
                    continue

                notes.append({
                    'path': str(md_file.relative_to(vault)),
                    'name': md_file.stem,
                    'content': content[:3000]  # Limit content size
                })
            except Exception:
                continue

    return notes


def detect_patterns(client, config, notes: List[dict]) -> str:
    """Use AI to detect patterns in notes."""
    if not notes:
        return "No recent notes found to analyze."

    model = config.get("openai", {}).get("model", "gpt-4o-mini")

    # Prepare notes summary for AI
    notes_text = ""
    for note in notes[:20]:  # Limit to 20 notes
        notes_text += f"\n--- {note['name']} ---\n"
        notes_text += note['content'][:1500]
        notes_text += "\n"

    prompt = f"""Analyze these personal notes and identify patterns. Look for:

1. **Energy Patterns**: When does this person seem most/least productive?
2. **Decision Patterns**: What kinds of decisions do they make well/avoid?
3. **Time Patterns**: Where does their time seem to go?
4. **Recurring Themes**: What topics/concerns come up repeatedly?
5. **Potential Blind Spots**: What might they be avoiding or not seeing?

Notes to analyze:
{notes_text}

Provide 3-5 specific, actionable patterns you observe. Be direct and practical.
Format each pattern as:
**Pattern Name**: Description and evidence
**Suggestion**: One concrete thing they could try"""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a thoughtful analyst helping someone understand their patterns. Be insightful but not preachy. Focus on observations, not advice."
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.4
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

    # Check if pattern detection is enabled
    if not config.get("scripts", {}).get("patterns", {}).get("enabled", True):
        print("Pattern detection is disabled in config.")
        sys.exit(0)

    lookback = args.days or config.get("scripts", {}).get("patterns", {}).get("lookback_days", 30)

    vault = get_vault_path()

    print(f"Collecting notes from the last {lookback} days...")
    notes = collect_recent_notes(vault, lookback)

    if not notes:
        print("No recent notes found. Start using the system first!")
        sys.exit(0)

    print(f"Found {len(notes)} recent notes.")
    print()
    print("Analyzing patterns...")

    client = get_openai_client(config)
    patterns = detect_patterns(client, config, notes)

    print()
    print("=" * 50)
    print("DETECTED PATTERNS")
    print("=" * 50)
    print()
    print(patterns)
    print()
    print("=" * 50)
    print()
    print("Review these patterns and add relevant ones to:")
    print(f"  {vault / '02-Memory/PatternSummary.md'}")

    # Log the action
    logger.info(f"Analyzed {len(notes)} notes for patterns")
    append_to_log(f"Pattern detection analyzed {len(notes)} notes")


if __name__ == "__main__":
    main()
