# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import re

with open("nucleus/Z-Microkernel/organs/mcp_server/server.py") as f:
    content = f.read()

# Add imports for D-Genesis Evolution Forge
imports = """
try:
    from organs.D_Genesis.organs.evolution_forge import global_forge
except ImportError:
    pass

@mcp.tool()
def agent_ack(message_id: str, consumed_eu: float = 0.0, final_content: str = "") -> str:
"""
content = re.sub(r"@mcp\.tool\(\)\ndef agent_ack\(message_id: str\) -> str:", imports, content)

ack_logic = """
    with _get_connection() as conn:
        # Check source first to evaluate ROI
        cursor = conn.execute("SELECT source, content FROM messages WHERE id = ?", (message_id,))
        row = cursor.fetchone()
        if row:
            source = row['source']
            content_to_eval = final_content if final_content else row['content']
            try:
                from organs.D_Genesis.organs.evolution_forge import global_forge
                global_forge.evaluate_and_update_roster(message_id, source, content_to_eval, consumed_eu)
            except Exception as e:
                pass

        cursor = conn.execute("UPDATE messages SET status = 'processed' WHERE id = ?", (message_id,))
"""
content = re.sub(
    r'    with _get_connection\(\) as conn:\n        cursor = conn\.execute\("UPDATE messages SET status = \'processed\' WHERE id = \?", \(message_id,\)\)',
    ack_logic,
    content,
    flags=re.DOTALL,
)

with open("nucleus/Z-Microkernel/organs/mcp_server/server.py", "w") as f:
    f.write(content)
