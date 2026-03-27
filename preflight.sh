#!/bin/bash
PROJECT_DIR=$(dirname "$0")
LOG_FILE="$PROJECT_DIR/build_preflight.log"

echo "[$(date '+%H:%M:%S')] Starting Smart Preflight Checks..."

cd "$PROJECT_DIR" || exit 1

(
    set -e
    echo "Running Sync Unit/Integration Tests..."
    python3 -m unittest discover tests -v
    
    echo "Running Shell Integration Tests..."
    for test_script in tests/*.sh; do
        if [ -f "$test_script" ]; then
            bash "$test_script"
        fi
    done
) > "$LOG_FILE" 2>&1

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo "✅ PREFLIGHT SUCCESS: Code compiled and all Unit/Probe tests passed."
    rm -f "$LOG_FILE"
    exit 0
else
    echo "❌ PREFLIGHT FAILED (Exit Code: $EXIT_CODE)!"
    echo "=== ERROR DETAILS (Extracting relevant logs to save tokens) ==="
    grep -iE -A 10 -B 2 "error:|exception|failed|unresolved|expecting|traceback|not found" "$LOG_FILE" | head -n 50
    echo "==============================================================="
    exit $EXIT_CODE
fi
