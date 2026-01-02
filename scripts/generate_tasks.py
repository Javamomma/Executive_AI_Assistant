#!/usr/bin/env python3
"""
Generate task suggestions from your notes using AI.

This script analyzes your inbox, goals, and recent notes to suggest
prioritized tasks. Suggestions require your approval - nothing is
added automatically.

Usage:
    python generate_tasks.py
    python generate_tasks.py --max 10  # Generate up to 10 suggestions
"""

import sys
import argparse
from pathlib import Path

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
        description="AI-assisted task generation"
    )
    parser.add_argument(
        '--max',
        type=int,
        default=5,
        help='Maximum number of tasks to suggest (default: 5)'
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


def gather_context(vault: Path, config: dict) -> dict:
    """Gather relevant context for task generation."""
    context = {}

    # Read inbox
    inbox_path = vault / config.get("vault", {}).get("inbox_path", "01-Inbox/Inbox.md")
    if inbox_path.exists():
        context['inbox'] = read_markdown_file(inbox_path)[:3000]

    # Read 1-year goals
    goals_path = vault / "04-Goals/1-Year.md"
    if goals_path.exists():
        context['goals'] = read_markdown_file(goals_path)[:2000]

    # Read memory
    memory_path = vault / config.get("vault", {}).get("memory_path", "02-Memory/LongTermMemory.md")
    if memory_path.exists():
        context['memory'] = read_markdown_file(memory_path)[:2000]

    return context


def generate_tasks(client, config, context: dict, max_tasks: int) -> str:
    """Use AI to generate task suggestions."""
    model = config.get("openai", {}).get("model", "gpt-4o-mini")

    context_text = ""
    if 'inbox' in context:
        context_text += f"\n--- INBOX ---\n{context['inbox']}\n"
    if 'goals' in context:
        context_text += f"\n--- GOALS ---\n{context['goals']}\n"
    if 'memory' in context:
        context_text += f"\n--- MEMORY/INSIGHTS ---\n{context['memory']}\n"

    if not context_text.strip():
        return "No context found. Add items to your inbox or goals first."

    prompt = f"""Based on this person's inbox, goals, and notes, suggest {max_tasks} prioritized tasks.

Context:
{context_text}

For each task, provide:
1. **Task**: Clear, actionable task (start with a verb)
2. **Why**: Brief reason this matters (connect to goals if possible)
3. **Priority**: High/Medium/Low
4. **Time estimate**: Rough time needed

Focus on:
- Tasks that move toward stated goals
- Items that seem stuck or overdue
- Quick wins that would create momentum

Do NOT suggest:
- Vague tasks like "think about X"
- Tasks that require information not in the notes
- More than {max_tasks} tasks"""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a practical assistant helping someone decide what to work on. Be specific and actionable. No productivity philosophy - just concrete tasks."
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

    # Check if task generation is enabled
    if not config.get("scripts", {}).get("tasks", {}).get("enabled", True):
        print("Task generation is disabled in config.")
        sys.exit(0)

    max_tasks = args.max or config.get("scripts", {}).get("tasks", {}).get("max_suggestions", 5)

    vault = get_vault_path()

    print("Gathering context from your vault...")
    context = gather_context(vault, config)

    if not context:
        print("No context found. Add items to your inbox or goals first.")
        sys.exit(0)

    print(f"Generating up to {max_tasks} task suggestions...")

    client = get_openai_client(config)
    tasks = generate_tasks(client, config, context, max_tasks)

    print()
    print("=" * 50)
    print("SUGGESTED TASKS")
    print("=" * 50)
    print()
    print(tasks)
    print()
    print("=" * 50)
    print()
    print("These are suggestions only. Add the ones that resonate to your")
    print("task manager or daily plan.")

    # Log the action
    logger.info(f"Generated task suggestions")
    append_to_log(f"Generated {max_tasks} task suggestions")


if __name__ == "__main__":
    main()
