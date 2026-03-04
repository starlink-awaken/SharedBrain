#!/usr/bin/env python3
import sys
import time
import os

def main():
    print(f"[Mock Aider] Starting execution...")
    print(f"[Mock Aider] Arguments received: {sys.argv[1:]}")
    
    # Simulate some work
    print("[Mock Aider] Analyzing codebase...")
    time.sleep(1)
    print("[Mock Aider] Writing code...")
    time.sleep(1.5)
    
    # Check if environment variables were injected
    if "BOS_WORKSPACE_URI" in os.environ:
        print(f"[Mock Aider] Detected BOS Workspace: {os.environ['BOS_WORKSPACE_URI']}")
    
    print("[Mock Aider] Execution completed successfully.")
    sys.exit(0)

if __name__ == "__main__":
    main()
