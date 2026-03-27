#!/bin/bash
set -e

SKILL_NAME="leio-github-sync"
TARGET_DIR="$HOME/.openclaw/skills/$SKILL_NAME"

echo "Deploying $SKILL_NAME to $TARGET_DIR..."

mkdir -p "$TARGET_DIR/scripts"

cp SKILL.md "$TARGET_DIR/"
if [ -d "scripts" ]; then
    cp -r scripts/* "$TARGET_DIR/scripts/"
fi
if [ -f "preflight.sh" ]; then
    cp preflight.sh "$TARGET_DIR/"
fi

echo "Deployment successful."
