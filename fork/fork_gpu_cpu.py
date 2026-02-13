#!/usr/bin/env python3
"""Fork test: Parent burns GPU (using PyTorch), Child burns CPU."""
import argparse
import multiprocessing
import time
import os
import torch


def parse_args():
    parser = argparse.ArgumentParser(description="Fork GPU -> CPU stress test")
    parser.add_argument(
        "--duration",
        type=float,
        default=10.0,
        help="Test duration in seconds (default: 10)",
    )
    return parser.parse_args()


def cpu_burner(duration):
    """Generate CPU load for specified duration."""
    print(f"[Child PID: {os.getpid()}] Burning CPU...")
    start = time.time()
    while time.time() - start < duration:
        _ = [i**2 for i in range(500)]
    print(f"[Child PID: {os.getpid()}] CPU work done.")


def gpu_burner(duration):
    """Generate GPU load using PyTorch matrix multiplication."""
    print(f"[Parent PID: {os.getpid()}] Burning GPU...")
    if not torch.cuda.is_available():
        print("ERROR: No GPU available!")
        return

    x = torch.randn(4000, 4000, device='cuda')
    y = torch.randn(4000, 4000, device='cuda')
    
    start = time.time()
    while time.time() - start < duration:
        _ = torch.mm(x, y)
    print(f"[Parent PID: {os.getpid()}] GPU work done.")


def child_process(duration):
    cpu_burner(duration)


if __name__ == "__main__":
    args = parse_args()
    print(f"[Parent PID: {os.getpid()}] Test starting (GPU -> CPU)")
    
    p = multiprocessing.Process(target=child_process, args=(args.duration,))
    p.start()
    
    # Parent burns GPU while Child burns CPU
    gpu_burner(args.duration)
    
    p.join()
    print("Test completed.")