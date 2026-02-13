#!/usr/bin/env python3
"""Fork test: Both Parent and Child burn GPU (using Numba CUDA)."""
import argparse
from numba import cuda
import numpy as np
import math
import multiprocessing
import os
import time


def parse_args():
    parser = argparse.ArgumentParser(description="Fork GPU -> GPU stress test")
    parser.add_argument(
        "--duration",
        type=float,
        default=10.0,
        help="Test duration in seconds (default: 10)",
    )
    return parser.parse_args()


@cuda.jit
def gpu_kernel(array):
    """CUDA kernel that performs heavy trigonometric calculations to stress GPU."""
    pos = cuda.grid(1)
    if pos < array.size:
        # Heavy math operations to keep GPU cores busy
        for _ in range(5000): 
            val = array[pos]
            array[pos] = math.sin(val) * math.cos(val) + math.tan(val)


def run_gpu_load(name, duration):
    """Run continuous GPU load with VRAM allocation."""
    pid = os.getpid()
    print(f"[{name}] Process started! (PID: {pid}, duration: {duration}s)")
    
    try:
        # 1. Allocate large array for VRAM usage
        n = 50_000_000 
        host_array = np.ones(n, dtype=np.float32)

        # 2. Transfer data to GPU (VRAM usage starts here)
        device_array = cuda.to_device(host_array)

        # Grid configuration
        threads_per_block = 256
        blocks_per_grid = (n + (threads_per_block - 1)) // threads_per_block
        
        print(f"[{name}] GPU load running...")

        # 3. Generate continuous compute load for requested duration
        start = time.time()
        while time.time() - start < duration:
            gpu_kernel[blocks_per_grid, threads_per_block](device_array)
            cuda.synchronize()

    except KeyboardInterrupt:
        print(f"\n[{name}] Stopped.")
    except Exception as e:
        print(f"[{name}] Error: {e}")


def main(duration):
    if not cuda.is_available():
        print("Error: No CUDA-capable GPU found.")
        return

    parent_pid = os.getpid()
    print(f"[MAIN] Main process started (PID: {parent_pid})")

    # Create child process
    child_process = multiprocessing.Process(target=run_gpu_load, args=("CHILD", duration))
    child_process.start()
    
    print(f"[MAIN] Child process started (PID: {child_process.pid})")
    print(f"[INFO] Press CTRL+C to stop the test.")

    try:
        # Main process also generates load
        run_gpu_load("PARENT", duration)
    except KeyboardInterrupt:
        print("\n[MAIN] Shutting down...")
        child_process.terminate()
        child_process.join()
        print("[MAIN] All processes terminated.")

    child_process.join()


if __name__ == "__main__":
    args = parse_args()
    # Use 'spawn' method for CUDA compatibility
    # (avoids issues with forking after CUDA context initialization)
    multiprocessing.set_start_method('spawn', force=True)
    main(args.duration)
