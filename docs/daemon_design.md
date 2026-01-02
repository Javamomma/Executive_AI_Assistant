# Daemon Design

This document explains the optional daemon (background process) architecture.

## Current Status

**Daemons are disabled by default.** The current implementation focuses on on-demand scripts that you run when needed. This is intentional.

## Why Daemons Are Optional

Background processes that automatically modify your files are risky:
- They can corrupt data if bugs exist
- They run when you're not watching
- They add complexity and failure modes
- They consume resources continuously

For most users, on-demand scripts are sufficient and safer.

## When Daemons Make Sense

Daemons become useful when:
- You want automatic reminders about reviews
- You want file changes to trigger processing
- You need scheduled tasks without manual execution

## Daemon Principles

If you implement daemons, follow these principles:

### 1. Disabled by Default
```yaml
daemons:
  enabled: false  # Master switch
```

### 2. Individual Enable/Disable
Each daemon should be independently controllable.

### 3. Comprehensive Logging
Every action must be logged to `90-Logs/SystemLog.md`.

### 4. Safe Failure
If a daemon fails, it should:
- Log the error
- Not corrupt files
- Not crash other daemons
- Allow easy restart

### 5. Minimal Permissions
Daemons should only read/write what they need.

## Potential Daemon Implementations

### Review Reminder Daemon
```python
# Checks if daily/weekly review is overdue
# Sends notification (OS-level or file-based)
# Does NOT modify any vault files
```

### Inbox Watcher Daemon
```python
# Watches 01-Inbox/ for new files
# Appends new content to Inbox.md
# Useful for integrations (email, voice notes)
```

### Scheduled Summary Daemon
```python
# Runs summarize.py on a schedule
# Writes suggestions to a "pending review" file
# Requires explicit user action to apply
```

## Implementation Guide

If you want to build a daemon:

### Using System Schedulers

**macOS (launchd):**
```xml
<!-- ~/Library/LaunchAgents/com.executive-ai.review-reminder.plist -->
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.executive-ai.review-reminder</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/python</string>
        <string>/path/to/daemon/review_reminder.py</string>
    </array>
    <key>StartInterval</key>
    <integer>86400</integer>
    <key>StandardOutPath</key>
    <string>/path/to/daemon.log</string>
</dict>
</plist>
```

**Linux (systemd):**
```ini
# ~/.config/systemd/user/executive-ai-reminder.service
[Unit]
Description=Executive AI Review Reminder

[Service]
ExecStart=/path/to/python /path/to/daemon/review_reminder.py
Type=simple

[Install]
WantedBy=default.target
```

**Windows (Task Scheduler):**
Use the Task Scheduler GUI to create a basic task running the Python script.

### Daemon Template

```python
#!/usr/bin/env python3
"""
Example daemon template.
"""

import sys
import time
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    filename='daemon.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

def check_should_run():
    """Check if daemon is enabled in config."""
    # Load config and check daemons.enabled and specific daemon flag
    pass

def main_loop():
    """Main daemon loop."""
    logger.info("Daemon starting")

    while True:
        try:
            if not check_should_run():
                logger.info("Daemon disabled, exiting")
                break

            # Do work here

            # Sleep until next check
            time.sleep(3600)  # 1 hour

        except Exception as e:
            logger.error(f"Daemon error: {e}")
            time.sleep(60)  # Wait before retry

if __name__ == "__main__":
    main_loop()
```

## Current Daemon Stubs

The `.ai/daemons/` folder exists but is empty by default. If you create daemons, place them there with a README explaining each one.

## Recommendation

Start without daemons. Use the on-demand scripts. If you find yourself running the same script repeatedly at the same time each day, that's when a daemon might help.

Most users never need daemons. The manual approach—running scripts when you want them—is simpler and gives you more control.
