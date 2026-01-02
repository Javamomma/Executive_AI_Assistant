# Customization Guide

This document explains how to modify the system for your needs.

## General Principle

This is your system. Change anything that doesn't work for you. The templates and structures are starting points, not rules.

## Customizing the Vault

### Folder Structure

The numbered folders create a predictable order in Obsidian's file explorer:
- `00-` prefix = System files (rarely touched)
- `01-09` = Active daily use
- `90-99` = Background/logs

Feel free to:
- Rename folders to match your mental model
- Add new folders for specific areas (e.g., `06-Projects/`)
- Remove folders you don't use

Just update any wikilinks that reference moved files.

### Review Templates

The review templates have specific sections, but you can:

**Add sections:**
```markdown
## Gratitude
What am I thankful for today?
```

**Remove sections** you consistently skip—they're creating friction.

**Change timing:**
- If daily reviews feel like too much, try every other day
- If weekly reviews are too long, split them into two sessions
- If quarterly reviews are too short, you might not need them yet

**Adjust questions:**
The prompts are suggestions. Rewrite them in your voice.

### Goals Files

The 1/3/10 year structure is common but not universal:

**Different time horizons:**
- Some prefer 90-day / 1-year / 5-year
- Some only need 1-year goals
- Some prefer monthly themes instead of annual goals

**Different formats:**
- OKRs (Objectives and Key Results)
- Theme-based (Year of Learning, Year of Connection)
- Domain-based (Career, Health, Relationships)

### Memory Files

You might want to split LongTermMemory into:
- WorkInsights.md
- PersonalInsights.md
- RelationshipNotes.md

Or merge PatternSummary into LongTermMemory if the separation feels artificial.

## Customizing Scripts

### Configuration

All script behavior is controlled by `config.yaml`. Before modifying code, check if there's a config option.

### Common Customizations

**Change the AI model:**
```yaml
openai:
  model: "gpt-4o"  # Better quality, higher cost
```

**Adjust summarization threshold:**
```yaml
scripts:
  summarize:
    min_lines: 5  # Summarize smaller inboxes
```

**Enable dry-run mode:**
```yaml
safety:
  dry_run: true  # Preview changes without applying
```

### Modifying Script Behavior

The scripts are intentionally simple Python with minimal dependencies. If you know Python:

**Add a new script:**
1. Copy an existing script as template
2. Import utilities from `utils.py`
3. Follow the existing patterns

**Modify prompts:**
AI behavior is primarily controlled by the prompts in each script. Look for the `prompt = f"""` sections.

**Add new AI features:**
The OpenAI client pattern is established. Copy from `summarize.py` for new use cases.

## Integrations

### With Other Obsidian Plugins

Recommended compatible plugins:
- **Daily Notes**: Works perfectly with the review system
- **Calendar**: Adds calendar view for daily notes
- **Tasks**: Can sync with this system's task suggestions
- **Dataview**: Query your vault if you like metadata

### With Other Tools

**Adding items from email:**
```bash
# Forward emails to a script that calls ingest.py
python ingest.py "$(cat email_body.txt)"
```

**Voice capture:**
Use a transcription service, then:
```bash
python ingest.py "Voice note: $(transcribe audio.m4a)"
```

**Mobile capture:**
Obsidian mobile can sync with your vault. Add items directly to Inbox.md.

### With Task Managers

The system generates suggestions, not tasks. To integrate:

1. Run `generate_tasks.py`
2. Copy relevant tasks to your task manager
3. Keep this system for thinking, use task manager for doing

## Creating Your Own Templates

### Workflow Templates

Add to `05-Workflows/Templates/`:

```markdown
# [Workflow Name] Template

## When to Use
[Describe the trigger or situation]

## Steps
1. [First step]
2. [Second step]
3. [Third step]

## Checklist
- [ ] Item 1
- [ ] Item 2

## Notes
[Space for context]

## Carry Forward
[What to remember for next time]
```

### Project Templates

If you track projects:

```markdown
# Project: [Name]

## Status
[Active/On Hold/Complete]

## Goal
[One sentence]

## Next Actions
- [ ]

## Notes

## Completed
- [x] [date] Action
```

## When to Simplify

Signs you've over-customized:
- You avoid using the system because it's complex
- You spend more time maintaining than using
- You have features you never actually use

When this happens:
1. Archive your customizations
2. Return to the base templates
3. Add back only what you actually miss

## Sharing Customizations

If you create improvements others might use:
1. Fork the repository
2. Make your changes
3. Submit a pull request or share your fork

The community benefits from shared solutions.
