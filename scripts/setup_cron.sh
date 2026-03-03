#!/bin/bash
# ===========================================
# Setup daily cron job for News Curation Engine
# Runs every morning at 7:30 AM ET (before 8 AM post time)
# ===========================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
PYTHON_PATH="$(which python3)"
CRON_LOG="$PROJECT_DIR/cron.log"

echo "Setting up daily cron job..."
echo "  Project: $PROJECT_DIR"
echo "  Python:  $PYTHON_PATH"
echo "  Log:     $CRON_LOG"

# Create the cron entry (7:30 AM ET every day)
CRON_CMD="30 7 * * * cd $PROJECT_DIR && $PYTHON_PATH main.py >> $CRON_LOG 2>&1"

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "ContentCreation/main.py"; then
    echo "Cron job already exists. Updating..."
    crontab -l 2>/dev/null | grep -v "ContentCreation/main.py" | crontab -
fi

# Add new cron job
(crontab -l 2>/dev/null; echo "$CRON_CMD") | crontab -

echo "Cron job installed successfully!"
echo "  Schedule: Every day at 7:30 AM"
echo "  Command:  $CRON_CMD"
echo ""
echo "Verify with: crontab -l"
