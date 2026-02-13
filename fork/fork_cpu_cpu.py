#!/usr/bin/env python3
"""Fork test: Parent burns CPU, Child burns CPU."""
import argparse
import multiprocessing
import time
import os


def parse_args():
    parser = argparse.ArgumentParser(description="Fork CPU -> CPU stress test")
    parser.add_argument(
        "--duration",
        type=float,
        default=10.0,
        help="Test duration in seconds (default: 10)",
    )
    return parser.parse_args()


def cpu_burner(duration, who):
    """Generate CPU load for specified duration."""
    print(f"[{who} PID: {os.getpid()}] Burning CPU...")
    start = time.time()
    while time.time() - start < duration:
        _ = [i**2 for i in range(500)] 
    print(f"[{who} PID: {os.getpid()}] Done.")


def child_process(duration):
    cpu_burner(duration, "Child")


if __name__ == "__main__":
    args = parse_args()
    print(f"[Parent PID: {os.getpid()}] Test starting (CPU -> CPU)")
    p = multiprocessing.Process(target=child_process, args=(args.duration,))
    p.start()
    
    cpu_burner(args.duration, "Parent")
    
    p.join()
    print("Test completed.")