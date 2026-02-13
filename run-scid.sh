#!/bin/bash
# run-scid.sh - Launcher for scidCommunity on DGX SPARK

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Set required environment variables
export SCID_EXE_DIR="$SCRIPT_DIR"
export SCID_SHARE_DIR="$SCRIPT_DIR"
export SCID_PORTABLE=1

# Add current directory to PATH for tkscid
export PATH="$SCRIPT_DIR:$PATH"

# Create tkscid symlink if it doesn't exist
if [ ! -f "$SCRIPT_DIR/tkscid" ]; then
    ln -sf scidCommunity "$SCRIPT_DIR/tkscid"
fi

# Check if running on DGX SPARK
if [ -d /proc/device-tree ] && grep -q "nvidia" /proc/device-tree/compatible 2>/dev/null; then
    echo "Running on NVIDIA platform"
fi

echo "Starting scidCommunity..."
echo "  SCID_EXE_DIR: $SCID_EXE_DIR"
echo "  Script: $SCRIPT_DIR/tcl/start.tcl"
echo ""

# Launch scidCommunity with the start.tcl script
exec "$SCRIPT_DIR/tkscid" "$SCRIPT_DIR/tcl/start.tcl" "$@"
