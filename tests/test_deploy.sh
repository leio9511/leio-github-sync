#!/bin/bash
set -e

echo "Testing deploy.sh..."

TEMP_HOME=$(mktemp -d)
export HOME=$TEMP_HOME

cd /root/.openclaw/workspace/projects/leio-github-sync
./deploy.sh

if [ ! -f "$TEMP_HOME/.openclaw/skills/leio-github-sync/SKILL.md" ]; then
    echo "SKILL.md not found in deployment directory."
    exit 1
fi

if [ ! -d "$TEMP_HOME/.openclaw/skills/leio-github-sync/scripts" ]; then
    echo "scripts directory not found in deployment directory."
    exit 1
fi

echo "Deploy test passed."
rm -rf "$TEMP_HOME"
