import re

with open('bin/bos_daemon/main.py') as f:
    content = f.read()

# Replace everything between Component 5 and _os_state["healthy"] = True
pattern = r'(    # ── 5\. 能力注册表.*?logger\.info\("  ✅ \[CapabilityRegistry\] 在线。物理资产已并网。"\)\n    except Exception as exc:\n.*?logger\.warning\(f"  ⚠️  CapabilityRegistry 唤醒失败: \{exc\}"\)\n).*?(    _os_state\["healthy"\] = True)'

replacement = r'\1\n    # ── 6. 群体系统待命 (Swarm Standby) ───────────────────────────────────────\n    try:\n        from bin.bos_daemon.swarm_standby import start_swarm_standby_workers\n        start_swarm_standby_workers()\n        _os_state["components"]["SwarmStandby"] = {"status": "online"}\n        logger.info("  ✅ [SwarmStandby] 在线。被动群体 Worker 矩阵已上线。")\n    except Exception as exc:\n        _os_state["components"]["SwarmStandby"] = {"status": "error", "error": str(exc)}\n        logger.warning(f"  ⚠️  Swarm Standby 唤醒失败: {exc}")\n\n\2'

new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)

with open('bin/bos_daemon/main.py', 'w') as f:
    f.write(new_content)
print("Regex replace done.")
