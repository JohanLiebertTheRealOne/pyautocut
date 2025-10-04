#!/bin/bash
# Wrapper script to run autocut with the virtual environment

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Activate virtual environment and run autocut
"$SCRIPT_DIR/venv/bin/python" "$SCRIPT_DIR/autocut.py" "$@"
