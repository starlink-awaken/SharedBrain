
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import re

with open('nucleus/Z-Microkernel/organs/mcp_server/server.py') as f:
    content = f.read()

# Add imports for D-Memory Gateway at the top
imports = """
from typing import Any, List, Optional
import os
import sqlite3
import time
import uuid

import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from organs.D_Memory.organs.memory_gateway import global_memory_gateway
except ImportError:
    pass
"""
content = re.sub(r'from typing import.*?import uuid', imports, content, flags=re.DOTALL)

# Inject the MCP tools for memory reading and writing
mcp_memory_tools = """
@mcp.tool()
def read_memory(uri: str, token: str) -> str:
    \"\"\"Read long-term memory for your specific role. Requires cryptographic token.\"\"\"
    try:
        from organs.D_Memory.organs.memory_gateway import global_memory_gateway
        memories = global_memory_gateway.read_memory(uri, token)
        if not memories:
            return "No memories found."

        output = [f"--- Memories for {uri} ---"]
        for m in memories:
            output.append(f"[{m['timestamp']}] {m['content']}")
        return "\\n".join(output)
    except PermissionError as e:
        return f"CRITICAL SECURITY ALERT: {e}"
    except Exception as e:
        return f"Error: {e}"

@mcp.tool()
def write_memory(uri: str, token: str, content: str) -> str:
    \"\"\"Write to your role's long-term memory. Requires cryptographic token.\"\"\"
    try:
        from organs.D_Memory.organs.memory_gateway import global_memory_gateway
        mem_id = global_memory_gateway.write_memory(uri, token, content)
        return f"Memory successfully crystallized. ID: {mem_id}"
    except PermissionError as e:
        return f"CRITICAL SECURITY ALERT: {e}"
    except Exception as e:
        return f"Error: {e}"

def run():
"""
content = content.replace('def run():', mcp_memory_tools)

with open('nucleus/Z-Microkernel/organs/mcp_server/server.py', 'w') as f:
    f.write(content)
