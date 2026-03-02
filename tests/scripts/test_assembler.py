#!/usr/bin/env python3
import sys
import os
import json

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
# Inject organs directly
sys.path.insert(0, os.path.join(project_root, 'organs'))

from D_Genesis.organs.assembler import global_assembler

# We ask the Assembler to create a highly specific AstGrepSurgeon
# by mixing 4 orthogonal genes
genes = ["MT-01", "SK-12", "DK-02", "BC-01"]
print(f"Requesting assembly of 'AstGrepSurgeon' from genes: {genes}")

profile = global_assembler.assemble_role("AstGrepSurgeon", genes)

print("\n=== ASSEMBLED PROFILE METADATA ===")
print(f"Max EU Budget: {profile['max_budget_eu']}")
print(f"Required Tools: {profile['required_tools']}")

print("\n=== GENERATED HI-FI PROMPT ===")
print(profile['system_prompt'])
