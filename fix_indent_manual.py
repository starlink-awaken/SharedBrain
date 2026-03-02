with open('bin/bos_daemon/main.py') as f:
    lines = f.readlines()

out = []
for line in lines:
    if "── 6." in line or "SwarmStandby" in line or "start_swarm_standby_workers" in line or "Swarm Standby 唤醒失败" in line:
        continue
    out.append(line)

for i, line in enumerate(out):
    if "_os_state[\"healthy\"] = True" in line:
        insert_idx = i
        break

injection = """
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

out.insert(insert_idx, injection)

with open('bin/bos_daemon/main.py', 'w') as f:
    f.writelines(out)
