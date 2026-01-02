# How It Works

This document explains the structure and flow of the Executive AI Assistant.

## Overview

The system has two layers:
1. **The Vault**: An Obsidian-based file system that works without any automation
2. **The Scripts**: Optional Python tools that add AI-powered features

You can use the vault alone forever. The scripts are enhancements, not requirements.

## The Vault Structure

```
obsidian-vault/
├── 00-System/        # How the system works
├── 01-Inbox/         # Where everything starts
├── 02-Memory/        # Long-term insights
├── 03-Reviews/       # Regular reflection templates
├── 04-Goals/         # Direction and priorities
├── 05-Workflows/     # Reusable processes
├── 90-Logs/          # System activity
└── .ai/              # Script configuration
```

### Information Flow

```
[World] → Inbox → Processing → {Tasks, Memory, Trash}
                      ↑
               [Review Cycle]
```

1. **Everything enters through the Inbox**
   - Thoughts, tasks, ideas, inputs—all go here first
   - No organization at capture time
   - Speed and friction-reduction are priorities

2. **Reviews process the Inbox**
   - Daily review: Process items, plan the day
   - Weekly review: Check progress, adjust plans
   - Items become tasks, get filed, or get deleted

3. **Memory retains insights**
   - Patterns you notice go to PatternSummary
   - Important decisions go to LongTermMemory
   - Goals guide what you pay attention to

4. **Reviews connect to Goals**
   - Weekly reviews check alignment with 1-year goals
   - Quarterly reviews assess 3-year trajectory
   - Annual reviews refresh the long-term vision

## The Review Rhythm

| Review | Frequency | Time | Purpose |
|--------|-----------|------|---------|
| Daily | Every morning | 10 min | Clear inbox, set focus |
| Weekly | Friday or Sunday | 30 min | Assess progress, prepare week |
| Quarterly | End of quarter | 60-90 min | Evaluate goals, refresh priorities |
| Annual | Year's end | 2-3 hours | Major reflection and planning |

## The Scripts (Optional)

If you enable the Python scripts, they add:

### ingest.py
Quickly add items to your inbox from the command line.
```bash
python ingest.py "Call the dentist tomorrow"
```

### summarize.py
AI-powered analysis of your inbox to help you process faster.
```bash
python summarize.py
```

### detect_patterns.py
Finds recurring themes in your notes over time.
```bash
python detect_patterns.py --days 30
```

### generate_tasks.py
Suggests prioritized tasks based on your inbox and goals.
```bash
python generate_tasks.py
```

### update_memory.py
Extracts insights from reviews to add to long-term memory.
```bash
python update_memory.py
```

### How Scripts Are Safe

- **Never auto-modify**: Scripts suggest; you decide
- **Backup before changes**: Original files preserved
- **Dry-run mode**: Preview changes without applying
- **Minimal permissions**: Only read/write markdown
- **Logged actions**: Every operation is recorded

## Configuration

Scripts are configured via `obsidian-vault/.ai/config.yaml`:

```yaml
openai:
  api_key: "your-key"
  model: "gpt-4o-mini"

scripts:
  summarize:
    enabled: true
    min_lines: 10

safety:
  dry_run: false
  backup_before_modify: true
```

## Using Without AI

The vault is fully functional without scripts:

1. Open `obsidian-vault` in Obsidian
2. Use `01-Inbox/Inbox.md` to capture thoughts
3. Follow review templates on your schedule
4. Manually update memory and goals

Many people prefer this purely manual approach. It's simpler and requires no API costs.

## Using With AI

To enable AI features:

1. Run `python scripts/setup.py`
2. Edit `config.yaml` with your OpenAI API key
3. Run scripts as needed (they're not daemons)

AI features cost money (OpenAI API usage) but save time on processing. The choice is yours.
