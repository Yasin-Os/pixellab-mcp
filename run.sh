#!/usr/bin/env bash
# Start the PixelLab ST MCP server over stdio (Termux / Android).
# Keep stdout strictly clean — all MCP JSON-RPC 2.0 traffic uses stdio.

set -euo pipefail

# Resolve the directory where this script lives (avoids relying on `~`).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
    echo "[pixellab-mcp] Error: python3 not found. Install it in Termux with: pkg install python" >&2
    exit 1
fi

export PYTHONUNBUFFERED=1

# `exec` replaces the shell so signals and stdio pipes connect directly to Python.
exec python3 -u "$SCRIPT_DIR/server.py" "$@"
