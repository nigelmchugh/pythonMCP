#!/bin/bash
# MCP Server startup wrapper with logging

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "Starting MCP server..." >&2
echo "Python: $SCRIPT_DIR/venv/bin/python" >&2
echo "Working directory: $(pwd)" >&2

exec "$SCRIPT_DIR/venv/bin/python" "$SCRIPT_DIR/main.py" "$@"
