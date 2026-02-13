#!/usr/bin/env python3
"""Simple CPU load generator - prints parent PID in infinite loop."""
import argparse
import os
import time

def parse_args():
    parser = argparse.ArgumentParser(description="CPU load generator")
    parser.add_argument(
        "--duration",
        type=float,
        default=10.0,
        help="Test duration in seconds (default: 10)",
    )
    return parser.parse_args()


def cpu_load(duration):
    """Generate CPU load for the specified duration."""
    start = time.time()
    while time.time() - start < duration:
        print(os.getppid())

def main():
    args = parse_args()
    cpu_load(args.duration)

if __name__ == "__main__":
    main()
