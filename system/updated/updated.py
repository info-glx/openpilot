#!/usr/bin/env python3
"""NMK-Ai: OTA Updates permanently disabled for fleet stability."""
import time
import signal
import sys

def handle_signal(signum, frame):
    sys.exit(0)

def main():
    signal.signal(signal.SIGTERM, handle_signal)
    signal.signal(signal.SIGINT, handle_signal)
    while True:
        time.sleep(3600)

if __name__ == "__main__":
    main()
