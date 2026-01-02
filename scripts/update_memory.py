#!/usr/bin/env python3
"""
Update long-term memory from recent reviews.

This script helps extract and consolidate insights from your
daily and weekly reviews into your long-term memory file.

It suggests additions; you decide what to keep.

Usage:
    python update_memory.py
    python update_memory.py --days 14  # Look at last 14 days of reviews
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime, timedelta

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
        description="Extract insights for long-term memory"
    )
    parser.add_argument(
        '--days',
        type=int,
        default=7,
        help='Number of days to look back (default: 7)'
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


def collect_recent_reviews(vault: Path, days: int) -> list:
    """Collect recent daily and weekly reviews."""
    cutoff = datetime.now() - timedelta(days=days)
    reviews = []

    review_dirs = [
        "03-Reviews/Daily",
        "03-Reviews/Weekly",
    ]

    for dir_rel in review_dirs:
        dir_path = vault / dir_rel
        if not dir_path.exists():
            continue

        for md_file in dir_path.glob("*.md"):
            # Skip templates
            if "Template" in md_file.name:
                continue

            # Check modification time
            mtime = datetime.fromtimestamp(md_file.stat().st_mtime)
            if mtime < cutoff:
                continue

            try:
                content = read_markdown_file(md_file)
                if len(content) > 200:  # Skip nearly empty reviews
                    reviews.append({
                        'name': md_file.stem,
                        'date': mtime.strftime("%Y-%m-%d"),
                        'content': content[:4000]
                    })
            except Exception:
                continue

    return reviews


def extract_insights(client, config, reviews: list, existing_memory: str) -> str:
    """Use AI to extract insights worth remembering."""
    if not reviews:
        return "No recent reviews found."

    model = config.get("openai", {}).get("model", "gpt-4o-mini")

    reviews_text = ""
    for review in reviews:
        reviews_text += f"\n--- {review['name']} ({review['date']}) ---\n"
        reviews_text += review['content']
        reviews_text += "\n"

    prompt = f"""Analyze these recent reviews and extract insights worth adding to long-term memory.

Recent Reviews:
{reviews_text}

Existing Long-Term Memory (avoid duplicates):
{existing_memory[:2000]}

Extract insights in these categories:
1. **About Myself**: Self-knowledge, working style, energy patterns
2. **About My Work**: Professional insights, project learnings
3. **Decisions Made**: Important decisions and their reasoning
4. **Lessons Learned**: What would you tell your past self?

For each insight:
- Be specific (include context, dates if relevant)
- Be actionable (what should change?)
- Avoid duplicating what's already in memory

Format as bullet points I can copy directly into the memory file."""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are helping someone build their personal knowledge base. Extract only genuinely useful insights, not generic observations. Quality over quantity."
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=1200,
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

    vault = get_vault_path()

    print(f"Looking for reviews from the last {args.days} days...")
    reviews = collect_recent_reviews(vault, args.days)

    if not reviews:
        print("No recent reviews found.")
        print(f"Complete some daily or weekly reviews first!")
        sys.exit(0)

    print(f"Found {len(reviews)} recent reviews.")

    # Read existing memory
    memory_path = vault / config.get("vault", {}).get("memory_path", "02-Memory/LongTermMemory.md")
    existing_memory = ""
    if memory_path.exists():
        existing_memory = read_markdown_file(memory_path)

    print("Extracting insights...")

    client = get_openai_client(config)
    insights = extract_insights(client, config, reviews, existing_memory)

    print()
    print("=" * 50)
    print("SUGGESTED MEMORY ADDITIONS")
    print("=" * 50)
    print()
    print(insights)
    print()
    print("=" * 50)
    print()
    print("Review these insights and add the valuable ones to:")
    print(f"  {memory_path}")

    # Log the action
    logger.info(f"Extracted insights from {len(reviews)} reviews")
    append_to_log(f"Analyzed {len(reviews)} reviews for memory insights")


if __name__ == "__main__":
    main()
