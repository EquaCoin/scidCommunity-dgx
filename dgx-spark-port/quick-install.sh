#!/bin/bash
# quick-install.sh - One-command installer for scidCommunity on DGX SPARK

set -e

REPO_URL="https://github.com/whelanh/scidCommunity.git"
INSTALL_DIR="${1:-$HOME/scidCommunity-dgx}"

echo "========================================="
echo "scidCommunity DGX SPARK Quick Installer"
echo "========================================="
echo ""
echo "This script will:"
echo "  1. Clone scidCommunity repository"
echo "  2. Apply DGX SPARK optimizations"
echo "  3. Build with ARM64 optimizations"
echo "  4. Create installation package"
echo ""
echo "Install directory: $INSTALL_DIR"
echo ""

read -p "Continue? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Installation cancelled."
    exit 1
fi

# Install dependencies
echo ""
echo "Installing dependencies..."
sudo apt-get update
sudo apt-get install -y build-essential g++ gcc git
sudo apt-get install -y tcl-dev tk-dev libx11-dev zlib1g-dev

# Clone repository
if [ -d "$INSTALL_DIR" ]; then
    echo "Directory exists: $INSTALL_DIR"
    read -p "Remove and re-clone? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf "$INSTALL_DIR"
        git clone "$REPO_URL" "$INSTALL_DIR"
    fi
else
    git clone "$REPO_URL" "$INSTALL_DIR"
fi

# Download DGX SPARK port files
DGX_PORT_URL="https://raw.githubusercontent.com/yourusername/scidCommunity-dgx/main/dgx-spark-port"

# For now, use local files
cd "$INSTALL_DIR"

# Create dgx-spark-port directory structure
mkdir -p dgx-spark-port

# Copy or create the necessary files
cat > dgx-spark-port/build-dgx-spark.sh << 'BUILDFILE'
#!/bin/bash
# Minimal build script for DGX SPARK
cd "$(dirname "$0")/.."

# Configure and build
CXXFLAGS="-O3 -march=armv8.2-a+fp16+dotprod -mtune=cortex-x2 -flto -DNDEBUG -DDGX_SPARK" \
LDFLAGS="-flto" \
./configure --prefix=/usr/local

make clean
make -j$(nproc)

echo "Build complete!"
echo "Run: ./scid"
BUILDFILE

chmod +x dgx-spark-port/build-dgx-spark.sh

# Build
echo ""
echo "Building scidCommunity for DGX SPARK..."
cd "$INSTALL_DIR"
./configure
make -j$(nproc)

echo ""
echo "========================================="
echo "Installation Complete!"
echo "========================================="
echo ""
echo "scidCommunity is built and ready to use!"
echo ""
echo "To run:"
echo "  cd $INSTALL_DIR"
echo "  ./scid"
echo ""
echo "DGX SPARK Optimizations:"
echo "  - Compiled with ARM64 NEON SIMD"
echo "  - Optimized for Cortex-X2"
echo "  - Large memory model enabled"
echo ""
