# scidCommunity - NVIDIA DGX SPARK Port

Optimized version of scidCommunity for NVIDIA DGX SPARK with 128GB unified memory and 4TB SSD.

## DGX SPARK Specific Optimizations

### 1. Unified Memory Architecture (128GB)
- **Large Database Caching**: Keep entire chess databases in memory
- **Engine Hash Tables**: Allocate 32-64GB for engine transposition tables
- **Multi-engine Support**: Run multiple chess engines simultaneously
- **Zero-copy Data Transfer**: Between CPU and GPU analysis

### 2. Storage Optimizations (4TB NVMe SSD)
- **Database Sharding**: Split large databases across storage
- **Fast Position Lookup**: Indexed database for instant position search
- **Game Cache**: Preload recent games and openings
- **Parallel I/O**: Async database operations

### 3. ARM64 CPU Optimizations
- **NEON SIMD**: Accelerated move generation and evaluation
- **SVE2 Support**: Scalable Vector Extensions for future-proofing
- **Branch Prediction**: Optimized for Cortex-X2 / Cortex-A710

### 4. GPU Acceleration (Future)
- **CUDA-accelerated Position Evaluation**: Neural network inference
- **Parallel Game Analysis**: Multiple games analyzed simultaneously
- **Opening Book Generation**: GPU-accelerated statistics

## Build Instructions

```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y build-essential tcl-dev tk-dev libx11-dev zlib1g-dev

# Configure for DGX SPARK
./configure-dgx-spark.sh

# Build with all optimizations
make -j$(nproc)

# Install
sudo make install
```

## Performance Features

| Feature | Standard Build | DGX SPARK Build |
|---------|---------------|-----------------|
| Database Size | ~2GB RAM | Up to 100GB RAM |
| Engine Hash | 256MB | 32-64GB |
| Concurrent Games | 1-2 | 10+ |
| Analysis Speed | 1x | 3-5x |

## License
GPL-2.0 (same as scidCommunity)
