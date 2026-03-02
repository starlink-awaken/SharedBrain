"""
---
Type: Organ
Status: BETA
Version: 1.1.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
Constraint: "[!!] INTENT_DIGESTOR_SCAFFOLDING"
Summary: '意图消化器 (IntentDigestor)：负责将原始意图拆解为 IntentParticle 群落。'
---
"""
import json
import sqlite3
from typing import List, Dict, Any, Optional

from base_membrane import BaseMembrane
from intent_particle import IntentParticle, MetabolicStage


class IntentDigestor(BaseMembrane):
    """意图消化器 - 系统之胃"""

    def __init__(self, db_path: str = "organs/D-Execution/data/tasks.db"):
        super().__init__(metadata_path="organs/D-Execution/organs/intent_digestor.py")
        self.db_path = db_path
        self._init_metabolic_ledger()

    def _init_metabolic_ledger(self):
        """初始化代谢账本 (实事求是：状态必须落盘)"""
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS metabolic_particles (
                    id TEXT PRIMARY KEY,
                    parent_id TEXT,
                    root_id TEXT,
                    intent TEXT,
                    stage TEXT,
                    estimated_eu REAL,
                    actual_eu REAL,
                    expected_nectar REAL,
                    required_capabilities TEXT,
                    dependencies TEXT,
                    assigned_role TEXT,
                    payload TEXT,
                    retry_count INTEGER DEFAULT 0,
                    max_retries INTEGER DEFAULT 3,
                    failure_reason TEXT,
                    created_at REAL
                )
            """)
            conn.commit()
        except Exception as e:
            print(f"⚠️ [Digestor] Failed to init ledger: {e}")
        finally:
            conn.close()

    def ingest(self, raw_intent: str, context: Optional[Dict] = None) -> IntentParticle:
        """摄入原始意图。

        Args:
            raw_intent: 原始意图文本。
            context: 可选的上下文快照字典。

        Returns:
            新创建并落盘的 IntentParticle 实例。
        """
        print(f"🍽️ [Digestor] 正在摄入意图: {raw_intent[:50]}...")

        particle = IntentParticle(
            intent=raw_intent,
            stage=MetabolicStage.INGESTED,
            context_snapshot=context or {}
        )

        self._persist_particle(particle)
        return particle

    def digest(self, root_particle: IntentParticle) -> List[IntentParticle]:
        """消化意图：执行语义拆解逻辑。

        Args:
            root_particle: 待消化的根意图粒子。

        Returns:
            生成的子粒子列表。
        """
        print(f"🧬 [Digestor] 正在执行语义消化: {root_particle.id}")

        # 1. 更新根节点状态
        self._update_particle_stage(root_particle.id, MetabolicStage.DIGESTING)

        # 2. 语义拆解 (目前采用启发式 + 预设模式)
        sub_particles = []

        # 模式 A: 架构演化类任务
        if "架构" in root_particle.intent or "重构" in root_particle.intent:
            p1 = IntentParticle(
                parent_id=root_particle.id,
                root_id=root_particle.root_id,
                intent=f"全息图谱扫描: {root_particle.intent[:30]}",
                required_capabilities=["infra.scan", "hifi.read"],
                symphony_phase=2,
                estimated_eu=0.3
            )
            p2 = IntentParticle(
                parent_id=root_particle.id,
                root_id=root_particle.root_id,
                intent=f"逻辑实现: {root_particle.intent[:30]}",
                required_capabilities=["code.implementation"],
                symphony_phase=3,
                dependencies=[p1.id],
                estimated_eu=1.5
            )
            p3 = IntentParticle(
                parent_id=root_particle.id,
                root_id=root_particle.root_id,
                intent=f"打磨与文档: {root_particle.intent[:30]}",
                required_capabilities=["documentation", "code.refinement"],
                symphony_phase=4,
                dependencies=[p2.id],
                estimated_eu=0.5
            )
            sub_particles = [p1, p2, p3]
        else:
            # 模式 B: 通用任务拆解
            p1 = IntentParticle(
                parent_id=root_particle.id,
                root_id=root_particle.root_id,
                intent=f"上下文分析: {root_particle.intent[:30]}",
                required_capabilities=["theoretical.modeling"],
                symphony_phase=1,
                estimated_eu=0.2
            )
            p2 = IntentParticle(
                parent_id=root_particle.id,
                root_id=root_particle.root_id,
                intent=f"具体执行: {root_particle.intent[:30]}",
                required_capabilities=["heavy-lifting"],
                symphony_phase=3,
                dependencies=[p1.id],
                estimated_eu=1.0
            )
            sub_particles = [p1, p2]

        # 3. 物理落盘
        for p in sub_particles:
            self._persist_particle(p)
            print(f"  └─ 孵化意图粒子: {p.id} ({p.intent})")

        return sub_particles

    def fail_particle(self, p_id: str, reason: str):
        """记录粒子失败并尝试触发重试或排泄。

        Args:
            p_id: 粒子 ID。
            reason: 失败原因。
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM metabolic_particles WHERE id = ?", (p_id,)).fetchone()
        
        if not row:
            conn.close()
            return

        data = dict(row)
        # 兼容性处理
        if 'required_capabilities' not in data and 'required_caps' in data:
            data['required_capabilities'] = data.pop('required_caps')
            
        p = IntentParticle.from_dict(data)
        p.retry_count += 1
        p.failure_reason = reason
        
        if p.retry_count >= p.max_retries:
            p.stage = MetabolicStage.EXCRETED
            print(f"💀 [Digestor] 粒子 {p_id} 达到最大重试次数，已排泄。原因: {reason}")
        else:
            p.stage = MetabolicStage.ABSORBED # 回退到已吸收状态
            print(f"🔄 [Digestor] 粒子 {p_id} 失败，准备重试 ({p.retry_count}/{p.max_retries})。")

        conn.execute(
            "UPDATE metabolic_particles SET stage = ?, retry_count = ?, failure_reason = ? WHERE id = ?",
            (p.stage.value, p.retry_count, p.failure_reason, p_id)
        )
        conn.commit()
        conn.close()

    def _persist_particle(self, p: IntentParticle):
        """实事求是：每个粒子的诞生必须记录"""
        conn = sqlite3.connect(self.db_path)
        data = p.to_dict()
        conn.execute("""
            INSERT INTO metabolic_particles 
            (id, parent_id, root_id, intent, stage, estimated_eu, actual_eu, expected_nectar, required_capabilities, dependencies, retry_count, max_retries, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data['id'], data['parent_id'], data['root_id'], data['intent'], data['stage'],
            data['estimated_eu'], data['actual_eu'], data['expected_nectar'],
            json.dumps(data['required_capabilities']),
            json.dumps(data['dependencies']),
            data.get('retry_count', 0),
            data.get('max_retries', 3),
            data['birth_time']
        ))
        conn.commit()
        conn.close()

    def _update_particle_stage(self, p_id: str, stage: MetabolicStage):
        conn = sqlite3.connect(self.db_path)
        conn.execute("UPDATE metabolic_particles SET stage = ? WHERE id = ?", (stage.value, p_id))
        conn.commit()
        conn.close()

    def validate_internal_state(self) -> bool:
        """验证消化器内部状态 (实事求是：检查数据库连接)。"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute("SELECT 1 FROM metabolic_particles LIMIT 1")
            conn.close()
            return True
        except Exception:
            return False

# 全局单例
Digestor = IntentDigestor()
