from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Summary: 物理并网脚本 - 将本地与免费模型注册到认知网关。
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

import os
import sqlite3
import time
from pathlib import Path

import click

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# 环境定位
BOS_ROOT = os.environ.get("BOS_ROOT", os.getcwd())
DB_PATH = Path(BOS_ROOT) / str(ProjectPaths.get_core_db_path("cognitive.db"))


def register_nodes():
    click.echo(f"🚀 [Grid] 正在连接认知数据库: {DB_PATH}")
    os.makedirs(DB_PATH.parent, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 确保表存在 (虽然 Gateway 初始化时也会创建)
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS cognitive_pools (
        model_id      TEXT PRIMARY KEY,
        synapse_id    TEXT NOT NULL,
        provider_id   TEXT NOT NULL,
        iq_level      REAL NOT NULL,
        cost_per_1k   REAL NOT NULL,
        is_free       INTEGER NOT NULL DEFAULT 0,
        specialties   TEXT NOT NULL,
        quota_remains REAL NOT NULL DEFAULT 1.0,
        status        TEXT NOT NULL DEFAULT 'ONLINE',
        last_update   REAL NOT NULL
    );"""
    )

    now = time.time()
    nodes = [
        # (model_id, synapse_id, provider_id, iq_level, cost, is_free, specialties)
        (
            "deepseek-r1:8b",
            "synapse-ollama",
            "local",
            6.5,
            0.0,
            1,
            '["reasoning", "coding", "audit"]',
        ),
        ("llama3.1:8b", "synapse-ollama", "local", 6.0, 0.0, 1, '["general", "audit"]'),
        (
            "glm-4.6v-flash",
            "synapse-glm-local",
            "lan-local",
            7.5,
            0.0,
            1,
            '["vision", "general", "fast"]',
        ),
        (
            "llama-3.3-70b-versatile",
            "synapse-groq",
            "groq",
            8.5,
            0.0,
            1,
            '["reasoning", "fast", "audit"]',
        ),
        ("deepseek-chat", "synapse-deepseek", "deepseek", 8.5, 0.001, 0, '["general", "coding"]'),
    ]

    for n in nodes:
        cursor.execute(
            """
        INSERT OR REPLACE INTO cognitive_pools
        (model_id, synapse_id, provider_id, iq_level, cost_per_1k, is_free, specialties, last_update)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (*n, now),
        )
        click.echo(f"✅ 已并网节点: {n[0]} via {n[1]}")

    conn.commit()
    conn.close()
    click.echo("✨ [Grid] 认知网格并网完成。")


if __name__ == "__main__":
    register_nodes()
