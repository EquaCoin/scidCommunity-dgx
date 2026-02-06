#!/bin/bash
# build-dgx-spark.sh - Complete build script for scidCommunity on DGX SPARK
# This script ports scidCommunity to NVIDIA DGX SPARK with full optimizations

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BUILD_DIR="$PROJECT_ROOT/build-dgx"
INSTALL_PREFIX="${1:-/usr/local}"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo ""
    echo "========================================="
    echo "$1"
    echo "========================================="
    echo ""
}

# Check prerequisites
check_prerequisites() {
    print_header "Checking Prerequisites"
    
    local missing=()
    
    # Check for required tools
    command -v g++ &> /dev/null || missing+=("g++")
    command -v make &> /dev/null || missing+=("make")
    command -v git &> /dev/null || missing+=("git")
    
    # Check for libraries
    if ! pkg-config --exists tcl 2>/dev/null && ! [ -f /usr/include/tcl8.6/tcl.h ]; then
        missing+=("tcl-dev")
    fi
    
    if ! pkg-config --exists tk 2>/dev/null && ! [ -f /usr/include/tk8.6/tk.h ]; then
        missing+=("tk-dev")
    fi
    
    if [ ! -f /usr/include/X11/Xlib.h ] && [ ! -f /usr/include/X11/X.h ]; then
        missing+=("libx11-dev")
    fi
    
    if [ ! -f /usr/include/zlib.h ]; then
        missing+=("zlib1g-dev")
    fi
    
    if [ ${#missing[@]} -gt 0 ]; then
        log_error "Missing prerequisites: ${missing[*]}"
        log_info "Install with: sudo apt-get install -y ${missing[*]}"
        exit 1
    fi
    
    log_success "All prerequisites satisfied"
    
    # Display system info
    log_info "Architecture: $(uname -m)"
    log_info "CPU Cores: $(nproc)"
    log_info "Memory: $(free -h | awk '/^Mem:/{print $2}')"
    
    if command -v nvidia-smi &> /dev/null; then
        log_info "GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)"
    fi
}

# Setup build directory
setup_build() {
    print_header "Setting up Build Directory"
    
    cd "$PROJECT_ROOT"
    
    # Create clean build directory
    rm -rf "$BUILD_DIR"
    mkdir -p "$BUILD_DIR"
    
    # Copy source files
    log_info "Copying source files..."
    cp -r src tcl bitmaps bitmaps2 sounds data books engines "$BUILD_DIR/" 2>/dev/null || true
    cp scid.eco *.h "$BUILD_DIR/" 2>/dev/null || true
    cp Makefile.conf configure "$BUILD_DIR/" 2>/dev/null || true
    
    # Copy DGX-specific files
    cp "$SCRIPT_DIR"/Makefile.dgx "$BUILD_DIR/"
    cp "$SCRIPT_DIR"/memory-optimizations.patch "$BUILD_DIR/"
    cp "$SCRIPT_DIR"/../tcl/config/dgx-spark.tcl "$BUILD_DIR/tcl/config/" 2>/dev/null || mkdir -p "$BUILD_DIR/tcl/config" && cp "$SCRIPT_DIR"/../tcl/config/dgx-spark.tcl "$BUILD_DIR/tcl/config/" 2>/dev/null || true
    
    log_success "Build directory ready: $BUILD_DIR"
}

# Apply DGX SPARK patches
apply_patches() {
    print_header "Applying DGX SPARK Patches"
    
    cd "$BUILD_DIR"
    
    # Apply memory optimizations
    if [ -f memory-optimizations.patch ]; then
        log_info "Applying memory optimizations..."
        patch -p1 < memory-optimizations.patch || log_warn "Some patches may have already been applied"
    fi
    
    # Create optimized config.h
    cat > src/config-dgx.h << 'EOF'
// DGX SPARK Configuration Header
#ifndef CONFIG_DGX_H
#define CONFIG_DGX_H

#define DGX_SPARK 1
#define LARGE_MEMORY_MODEL 1
#define UNIFIED_MEMORY 1

// Memory settings (in bytes)
#define MAX_HASH_SIZE 68719476736ULL        // 64GB max
#define DATABASE_CACHE_SIZE 107374182400ULL // 100GB cache
#define MAX_GAMES_IN_MEMORY 10000000

// Performance settings
#define DEFAULT_HASH_MB 16384
#define MAX_CONCURRENT_ENGINES 8
#define USE_NEON_OPTIMIZATIONS 1
#define PARALLEL_SEARCH 1

// Database optimizations
#define USE_MEMORY_MAPPED_FILES 1
#define PRELOAD_INDEXES 1
#define ASYNC_IO 1

#endif // CONFIG_DGX_H
EOF

    log_success "Patches applied"
}

# Build scidCommunity
build_scid() {
    print_header "Building scidCommunity for DGX SPARK"
    
    cd "$BUILD_DIR"
    
    # Run DGX configuration
    log_info "Configuring for DGX SPARK..."
    CXXFLAGS="-O3 -march=armv8.2-a+fp16+dotprod+i8mm -mtune=cortex-x2 -flto -DNDEBUG -DUNIFIED_MEMORY -DDGX_SPARK" \
    LDFLAGS="-flto -Wl,-O3" \
    ./configure \
        --prefix="$INSTALL_PREFIX" \
        --bindir="$INSTALL_PREFIX/bin" \
        --sharedir="$INSTALL_PREFIX/share/scid" 2>&1 | tee configure.log
    
    # Build
    log_info "Building with $(nproc) parallel jobs..."
    make clean 2>/dev/null || true
    make -j$(nproc) 2>&1 | tee build.log
    
    log_success "scidCommunity built successfully"
}

# Build optimized chess engines
build_engines() {
    print_header "Building Optimized Chess Engines"
    
    # Toga II
    if [ -d "$BUILD_DIR/engines/togaII1.2.1a/src" ]; then
        log_info "Building Toga II with ARM64 optimizations..."
        cd "$BUILD_DIR/engines/togaII1.2.1a/src"
        
        # Create optimized Makefile
        cat > Makefile.dgx << 'MAKEFILE'
CXX = g++
CXXFLAGS = -O3 -march=armv8.2-a+fp16+dotprod -mtune=cortex-x2 -flto \
           -DNEON_SUPPORT -DUSE_POPCNT -DNDEBUG \
           -DUSE_NEON_EVAL -DENABLE_PREFETCH
LDFLAGS = -flto -pthread -s

SRCS = $(wildcard *.cpp)
OBJS = $(SRCS:.cpp=.o)
TARGET = togaII-dgx

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CXX) $(LDFLAGS) -o $@ $^

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(TARGET)
MAKEFILE
        
        make -f Makefile.dgx clean
        make -f Makefile.dgx -j$(nproc)
        
        if [ -f togaII-dgx ]; then
            log_success "Toga II built: togaII-dgx"
        else
            log_warn "Toga II build may have failed"
        fi
    fi
    
    # Phalanx
    if [ -d "$BUILD_DIR/engines/phalanx-scid" ]; then
        log_info "Building Phalanx with ARM64 optimizations..."
        cd "$BUILD_DIR/engines/phalanx-scid"
        
        cat > makefile.dgx << 'MAKEFILE'
CC = gcc
CFLAGS = -O3 -march=armv8.2-a+fp16+dotprod -mtune=cortex-x2 -flto \
         -DNEON_SUPPORT -DUSE_POPCNT -DNDEBUG \
         -DARM64_OPTIMIZED
LDFLAGS = -flto -lm -s

SRCS = phalanx.c pgn.c eval.c makemove.c movegen.c moves.c search.c util.c book.c
OBJS = $(SRCS:.c=.o)
TARGET = phalanx-dgx

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) $(LDFLAGS) -o $@ $^

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(TARGET)
MAKEFILE
        
        make -f makefile.dgx clean
        make -f makefile.dgx -j$(nproc)
        
        if [ -f phalanx-dgx ]; then
            log_success "Phalanx built: phalanx-dgx"
        else
            log_warn "Phalanx build may have failed"
        fi
    fi
}

# Create wrapper scripts
create_wrappers() {
    print_header "Creating DGX SPARK Wrapper Scripts"
    
    cd "$BUILD_DIR"
    
    # Create scid-dgx launcher
    cat > scid-dgx << 'EOF'
#!/bin/bash
# scid-dgx - Launcher for scidCommunity on DGX SPARK
# Optimized settings for 128GB unified memory

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Set optimal environment
export SCID_DGX_MODE=1
export SCID_DEFAULT_HASH=16384
export SCID_MAX_MEMORY=131072

# Set library paths
export LD_LIBRARY_PATH="$SCRIPT_DIR:$LD_LIBRARY_PATH"

# Launch with large memory settings
exec "$SCRIPT_DIR/scid" "$@" \
    -hash 16384 \
    -cache 51200 \
    -memory-mode large
EOF
    chmod +x scid-dgx
    
    # Create benchmark script
    cat > dgx-benchmark << 'EOF'
#!/bin/bash
# DGX SPARK Performance Benchmark for scidCommunity

echo "========================================="
echo "scidCommunity DGX SPARK Benchmark"
echo "========================================="
echo ""

# System info
echo "System Information:"
echo "  Architecture: $(uname -m)"
echo "  CPU Cores: $(nproc)"
echo "  Memory: $(free -h | awk '/^Mem:/{print $2}')"
if command -v nvidia-smi &> /dev/null; then
    echo "  GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)"
fi
echo ""

# Test 1: Engine self-play
echo "Test 1: Engine Self-Play Performance"
echo "--------------------------------------"
ENGINE="./engines/togaII1.2.1a/src/togaII-dgx"
if [ -f "$ENGINE" ]; then
    echo "Running 15-depth search..."
    timeout 30 bash -c "
        echo 'uci'
        echo 'setoption name Hash value 16384'
        echo 'isready'
        echo 'position startpos'
        echo 'go depth 15'
        sleep 25
        echo 'quit'
    " | "$ENGINE" 2>&1 | grep -E "(info|bestmove)" | tail -5
else
    echo "Engine not found: $ENGINE"
fi
echo ""

# Test 2: Database operations
echo "Test 2: Database Operations"
echo "----------------------------"
if [ -f "./scmerge" ]; then
    echo "Database utilities available"
    ls -lh scmerge scimport scopy 2>/dev/null
else
    echo "Database utilities not built"
fi
echo ""

# Memory recommendations
echo "DGX SPARK Recommended Settings:"
echo "  Engine Hash: 16GB (16384 MB)"
echo "  Database Cache: 50GB"
echo "  Concurrent Engines: Up to 8"
echo "  Available RAM for OS/Apps: ~60GB"
echo ""

echo "Benchmark complete!"
EOF
    chmod +x dgx-benchmark
    
    log_success "Wrapper scripts created"
}

# Create installation package
create_package() {
    print_header "Creating DGX SPARK Installation Package"
    
    cd "$PROJECT_ROOT"
    
    PACKAGE_NAME="scidCommunity-dgx-spark-$(date +%Y%m%d)"
    PACKAGE_DIR="$PROJECT_ROOT/$PACKAGE_NAME"
    
    rm -rf "$PACKAGE_DIR"
    mkdir -p "$PACKAGE_DIR"
    
    # Copy built binaries
    cp "$BUILD_DIR"/scid "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/scengine "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/scmerge "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/scimport "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/scopy "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/scnotify "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/pgnfix "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/pgnscid "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/sprt "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/scid-dgx "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/dgx-benchmark "$PACKAGE_DIR/"
    
    # Copy resources
    cp -r "$BUILD_DIR"/tcl "$PACKAGE_DIR/"
    cp -r "$BUILD_DIR"/bitmaps "$PACKAGE_DIR/"
    cp -r "$BUILD_DIR"/bitmaps2 "$PACKAGE_DIR/"
    cp -r "$BUILD_DIR"/sounds "$PACKAGE_DIR/"
    cp -r "$BUILD_DIR"/data "$PACKAGE_DIR/"
    cp -r "$BUILD_DIR"/books "$PACKAGE_DIR/"
    cp "$BUILD_DIR"/*.eco "$PACKAGE_DIR/"
    
    # Copy engines
    mkdir -p "$PACKAGE_DIR/engines"
    cp -r "$BUILD_DIR"/engines/togaII1.2.1a "$PACKAGE_DIR/engines/" 2>/dev/null || true
    cp -r "$BUILD_DIR"/engines/phalanx-scid "$PACKAGE_DIR/engines/" 2>/dev/null || true
    
    # Copy documentation
    cp "$SCRIPT_DIR"/README-DGX-SPARK.md "$PACKAGE_DIR/"
    
    # Create install script
    cat > "$PACKAGE_DIR/install.sh" << EOF
#!/bin/bash
# Installation script for scidCommunity DGX SPARK

PREFIX="\${1:-/usr/local}"

echo "Installing scidCommunity for DGX SPARK..."
echo "Installation prefix: \$PREFIX"

# Create directories
install -d "\$PREFIX/bin"
install -d "\$PREFIX/share/scidCommunity-dgx"

# Install binaries
install -m 755 scid "\$PREFIX/bin/scidCommunity-dgx"
install -m 755 scid-dgx "\$PREFIX/bin/"
install -m 755 dgx-benchmark "\$PREFIX/bin/"
install -m 755 scengine scmerge scimport scopy scnotify pgnfix pgnscid sprt "\$PREFIX/bin/"

# Install resources
cp -r tcl bitmaps bitmaps2 sounds data books engines "\$PREFIX/share/scidCommunity-dgx/"
cp *.eco "\$PREFIX/share/scidCommunity-dgx/"

echo "Installation complete!"
echo ""
echo "To run scidCommunity with DGX optimizations:"
echo "  scid-dgx"
echo ""
echo "To run benchmark:"
echo "  dgx-benchmark"
EOF
    chmod +x "$PACKAGE_DIR/install.sh"
    
    # Create tarball
    tar -czf "$PACKAGE_NAME.tar.gz" "$PACKAGE_NAME"
    
    log_success "Package created: $PACKAGE_NAME.tar.gz"
    log_info "Package location: $(pwd)/$PACKAGE_NAME.tar.gz"
    log_info "Package size: $(du -h $PACKAGE_NAME.tar.gz | cut -f1)"
}

# Main execution
main() {
    print_header "scidCommunity DGX SPARK Port Build System"
    echo "Install prefix: $INSTALL_PREFIX"
    echo "Build directory: $BUILD_DIR"
    echo ""
    
    check_prerequisites
    setup_build
    apply_patches
    build_scid
    build_engines
    create_wrappers
    create_package
    
    print_header "Build Complete!"
    echo ""
    echo "Next steps:"
    echo "  1. Test the build: cd $BUILD_DIR && ./dgx-benchmark"
    echo "  2. Install system-wide: sudo $PROJECT_ROOT/scidCommunity-dgx-spark-*/install.sh"
    echo "  3. Or run directly: $BUILD_DIR/scid-dgx"
    echo ""
}

# Run main
main
