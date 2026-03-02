
with open('bin/bos_daemon/main.py') as f:
    lines = f.readlines()

new_lines = []
skip = False
for line in lines:
    if "── 6. 群体系统待命" in line:
        skip = True
        new_lines.append("    # ── 6. 群体系统待命 (Swarm Standby) ───────────────────────────────────────\n")
        new_lines.append("    try:\n")
        new_lines.append("        from bin.bos_daemon.swarm_standby import start_swarm_standby_workers\n")
        new_lines.append("        start_swarm_standby_workers()\n")
        new_lines.append("        _os_state[\"components\"][\"SwarmStandby\"] = {\"status\": \"online\"}\n")
        new_lines.append("        logger.info(\"  ✅ [SwarmStandby] 在线。被动群体 Worker 矩阵已上线。\")\n")
        new_lines.append("    except Exception as exc:\n")
        new_lines.append("        _os_state[\"components\"][\"SwarmStandby\"] = {\"status\": \"error\", \"error\": str(exc)}\n")
        new_lines.append("        logger.warning(f\"  ⚠️  Swarm Standby 唤醒失败: {exc}\")\n\n")
        continue

    if skip and "_os_state[\"healthy\"] = True" in line:
        skip = False

    if not skip:
        new_lines.append(line)

with open('bin/bos_daemon/main.py', 'w') as f:
    f.writelines(new_lines)
