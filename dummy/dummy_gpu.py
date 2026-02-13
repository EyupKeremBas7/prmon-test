#!/usr/bin/env python3
"""GPU stress test using Numba CUDA - generates heavy compute and VRAM load."""
import argparse
from numba import cuda
import numpy as np
import math
import time


@cuda.jit
def gpu_kernel(array):
    """CUDA kernel that performs heavy trigonometric calculations to stress GPU."""
    pos = cuda.grid(1)
    if pos < array.size:
        # Heavy math operations to keep GPU cores busy
        for _ in range(5000): 
            val = array[pos]
            array[pos] = math.sin(val) * math.cos(val) + math.tan(val)


def parse_args():
    parser = argparse.ArgumentParser(description="GPU stress test with Numba CUDA")
    parser.add_argument(
        "--duration",
        type=float,
        default=10.0,
        help="Test duration in seconds (default: 10)",
    )
    return parser.parse_args()


def main(duration):
    # 1. Allocate large array for VRAM usage (~200-400MB)
    n = 50_000_000 
    print(f"Creating array with {n} elements in RAM...")
    host_array = np.ones(n, dtype=np.float32)

    # 2. Transfer data to GPU (VRAM usage starts here)
    print("Transferring data to GPU memory (VRAM)...")
    device_array = cuda.to_device(host_array)

    # Grid configuration
    threads_per_block = 256
    blocks_per_grid = (n + (threads_per_block - 1)) // threads_per_block

    print(f"Process started for {duration}s. Press CTRL+C to stop early.")
    
    try:
        # 3. Generate compute load for the requested duration
        start = time.time()
        while time.time() - start < duration:
            gpu_kernel[blocks_per_grid, threads_per_block](device_array)
            # Synchronize GPU with CPU to maximize utilization
            cuda.synchronize()
           
    except KeyboardInterrupt:
        print("\nTest stopped, releasing GPU resources.")


if __name__ == "__main__":
    args = parse_args()
    if cuda.is_available():
        main(args.duration)
    else:
        print("Error: No CUDA-capable GPU found.")
