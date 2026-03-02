import re

with open('bin/bos_daemon/main.py') as f:
    content = f.read()

# Remove duplicated standby sections if they exist
fixed_content = re.sub(r'(    # ── 6\. 群体系统待命.*?except Exception as exc:.*?logger\.warning\(f"  ⚠️  Swarm Standby 唤醒失败: \{exc\}"\)\n)+', '', content, flags=re.DOTALL)

# Re-insert the correct one right before _os_state["healthy"] = True
standby_code = """
    # ── 6. 群体系统待命 (Swarm Standby) ───────────────────────────────────────
    try:
        from bin.bos_daemon.swarm_standby import start_swarm_standby_workers
        start_swarm_standby_workers()
        _os_state["components"]["SwarmStandby"] = {"status": "online"}
        logger.info("  ✅ [SwarmStandby] 在线。被动群体 Worker 矩阵已上线。")
    except Exception as exc:
        _os_state["components"]["SwarmStandby"] = {"status": "error", "error": str(exc)}
        logger.warning(f"  ⚠️  Swarm Standby 唤醒失败: {exc}")

"""

fixed_content = fixed_content.replace('    _os_state["healthy"] = True', standby_code + '    _os_state["healthy"] = True')

with open('bin/bos_daemon/main.py', 'w') as f:
    f.write(fixed_content)

print("Daemon fixed.")
