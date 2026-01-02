# Executive AI Assistant

An open-source, Obsidian-based Personal AI Assistant system designed for thoughtful professionals.

## What This Is

A personal operating system you can clone, open in Obsidian, and begin using the same day with zero configuration. This is not a product, SaaS, or company—it's a free tool for organizing your thinking.

## Quick Start

1. **Clone this repository**
   ```bash
   git clone https://github.com/your-username/Executive_AI_Assistant.git
   ```

2. **Open in Obsidian**
   - Download [Obsidian](https://obsidian.md) (free)
   - Open as vault: `Executive_AI_Assistant/obsidian-vault`

3. **Start using it**
   - Begin with `01-Inbox/Inbox.md` for capturing thoughts
   - Use the Daily Review template each morning
   - The system works immediately—no AI scripts required

## Optional: AI-Powered Features

To enable automated summarization and pattern detection:

```bash
cd scripts
pip install -r requirements.txt
python setup.py
```

See `docs/how_it_works.md` for details.

## Repository Structure

```
├── obsidian-vault/          # Your Obsidian vault (the main system)
│   ├── 00-System/           # Core principles and configuration
│   ├── 01-Inbox/            # Capture everything here first
│   ├── 02-Memory/           # Long-term memory and patterns
│   ├── 03-Reviews/          # Daily, weekly, quarterly, annual templates
│   ├── 04-Goals/            # 1-year, 3-year, 10-year vision
│   ├── 05-Workflows/        # Reusable processes
│   └── 90-Logs/             # System activity logs
├── scripts/                 # Optional Python automation
└── docs/                    # Philosophy and customization guides
```

## Philosophy

This system assumes you are intelligent but busy. It does not optimize for productivity theater or hustle culture. It optimizes for clarity, calm, and sustainable progress.

Read more: `docs/philosophy.md`

## License

MIT License - Use freely, modify freely, share freely.
