#!/bin/bash
# scid-dgx.sh - Clean launcher for scidCommunity on DGX SPARK

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Ensure tkscid symlink exists
[ -f "$SCRIPT_DIR/tkscid" ] || ln -sf scidCommunity "$SCRIPT_DIR/tkscid"

# Set environment
export SCID_EXE_DIR="$SCRIPT_DIR"
export SCID_SHARE_DIR="$SCRIPT_DIR"

# Launch
echo "Starting scidCommunity on DGX SPARK..."
exec "$SCRIPT_DIR/tkscid" "$SCRIPT_DIR/tcl/start.tcl" "$@" &

# Show window info after short delay
sleep 2
WINDOW=$(xdotool search --name "ScidCommunity" 2>/dev/null | head -1)
if [ -n "$WINDOW" ]; then
    echo "✓ ScidCommunity window created (ID: $WINDOW)"
    xdotool windowactivate "$WINDOW" 2>/dev/null || true
else
    echo "Note: Window may still be loading..."
fi
