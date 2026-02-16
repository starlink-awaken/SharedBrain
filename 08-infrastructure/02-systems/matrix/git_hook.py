import subprocess
import os
import sys


def update_matrix_from_git():
    print("[MatrixHook] Detecting changes...")
    try:
        active_rfc_dir = "06-context/01-rfc/active"
        if os.path.exists(active_rfc_dir):
            rfcs = [f for f in os.listdir(active_rfc_dir) if f.endswith(".md")]
            print(f"[MatrixHook] Found {len(rfcs)} active RFCs.")
    except Exception as e:
        print(f"[MatrixHook] Error: {e}")


if __name__ == "__main__":
    update_matrix_from_git()
