#!/usr/bin/env python3
import subprocess
import sys
import os
import time

# ANSI colors
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_header(msg):
    print(f"\n{Colors.HEADER}{Colors.BOLD}=== {msg} ==={Colors.ENDC}")

def run_script(script_name):
    script_path = os.path.join(os.path.dirname(__file__), script_name)
    print_header(f"Running {script_name}")
    
    start_time = time.time()
    try:
        # Flush stdout to ensure order
        sys.stdout.flush()
        result = subprocess.run([sys.executable, script_path], check=False)
        duration = time.time() - start_time
        
        if result.returncode == 0:
            print(f"\n{Colors.OKGREEN}✓ {script_name} passed in {duration:.2f}s{Colors.ENDC}")
            return True
        else:
            print(f"\n{Colors.FAIL}✗ {script_name} failed (exit code {result.returncode}) in {duration:.2f}s{Colors.ENDC}")
            return False
    except Exception as e:
        print(f"\n{Colors.FAIL}✗ Error running {script_name}: {e}{Colors.ENDC}")
        return False

def main():
    print(f"{Colors.BOLD}Starting SharedBrain Patrol...{Colors.ENDC}")
    print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    scripts = ['lint.py', 'synapse_scan.py']
    failed_scripts = []
    
    for script in scripts:
        if not run_script(script):
            failed_scripts.append(script)
            
    print_header("Patrol Summary")
    if not failed_scripts:
        print(f"{Colors.OKGREEN}All systems operational. No issues detected.{Colors.ENDC}")
        sys.exit(0)
    else:
        print(f"{Colors.FAIL}Issues detected in the following modules:{Colors.ENDC}")
        for script in failed_scripts:
            print(f"  - {script}")
        print(f"\n{Colors.WARNING}Please review the logs above and fix the issues.{Colors.ENDC}")
        sys.exit(1)

if __name__ == "__main__":
    main()
