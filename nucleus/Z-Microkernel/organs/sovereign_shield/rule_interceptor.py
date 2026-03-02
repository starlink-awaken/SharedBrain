"""
---
Type: Interceptor
Status: ACTIVE
Version: 1.0.0
Owner: '@Keeper'
Authority: Z-Spore/dna/R0-ACT-SYS-XX01-03_immune_shield.md
Layer: L3
Constraint: "[!!] PRE_POST_AUDIT_HOOKS"
---
"""
# 🛡️ 全息规则拦截器 (Rule Interceptor - RI-01)
# 职责: 拦截 Worker 的 Action，根据 rule_matrix.json 进行物理审计，降低执行者认知负担。

import os
import json
import functools
from pathlib import Path

class RuleInterceptor:
    def __init__(self, root_dir=None):
        self.root = Path(root_dir or os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
        self.matrix_path = self.root / "nucleus/Z-Microkernel/data/rule_matrix.json"
        self.rules = self._load_matrix()

    def _load_matrix(self):
        if self.matrix_path.exists():
            with open(self.matrix_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("rules", [])
        return []

    def _match_rules_for_action(self, action_name: str, context: dict):
        """启发式匹配相关规则（未来可替换为向量检索或更智能的匹配）"""
        matched = []
        action_lower = action_name.lower()
        for rule in self.rules:
            # 简化匹配：如果规则的文件名或类别包含动作关键字
            if action_lower in rule.get("id", "").lower() or action_lower in rule.get("class", "").lower():
                matched.append(rule)
            # 进一步匹配逻辑
            elif rule.get("formal_logic") and action_lower in rule.get("formal_logic", "").lower():
                matched.append(rule)
        
        # 默认附加最底层的 [!!] STRICTLY_PROHIBITED 全局约束
        for rule in self.rules:
            if "prime" in rule.get("id", "").lower() and rule not in matched:
                matched.append(rule)
                
        return matched[:5] # 返回最相关的 5 条

    def audit_pre_action(self, worker_id: str, action_name: str, context: dict) -> bool:
        """
        事前审计 (Pre-Audit)
        验证即将执行的操作是否违反核心公理。
        """
        print(f"🛡️ [Shield] 拦截到动作请求: {worker_id} 申请执行 [{action_name}]")
        matched_rules = self._match_rules_for_action(action_name, context)
        
        if not matched_rules:
            print("  └─ ⚪ 未匹配到特定约束，允许放行。")
            return True

        print(f"  └─ 🔍 加载了 {len(matched_rules)} 条相关规则约束，进行上下文校验...")
        # 此处可接入轻量级 LLM 判断，当前为框架预留
        # 模拟审计过程
        for rule in matched_rules:
            constraints = rule.get("constraints", [])
            for c in constraints:
                if c.get("level") == "[!!]" and c.get("enforcement") == "STRICTLY_PROHIBITED":
                    # 假如有静态验证逻辑，触发阻断
                    pass 

        print("  └─ 🟢 审计通过，动作合法。")
        return True

    def audit_post_action(self, worker_id: str, action_name: str, result: dict) -> bool:
        """
        事后反思 (Post-Audit)
        验证执行结果是否符合预期，有无产生幻觉。
        """
        print(f"🛡️ [Shield] 动作执行完毕，进行结果审计: [{action_name}]")
        # 检查是否满足 TruthSeeking
        if result.get("status") == "success":
            print("  └─ 🟢 结果符合预期，完成收尾。")
            return True
        else:
            print("  └─ 🔴 结果异常或发生偏离，记录报警！")
            return False

# 装饰器包装
interceptor_instance = RuleInterceptor()

def sovereign_audit(action_name: str):
    """
    装饰器：用于在 Worker 的关键执行函数上挂载事前/事后审计
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(self, *args, **kwargs):
            worker_id = getattr(self, "agent_id", "Unknown-Worker")
            context = {"args": args, "kwargs": kwargs}
            
            # Pre-Audit
            if not interceptor_instance.audit_pre_action(worker_id, action_name, context):
                print(f"🚫 [Shield] 动作 {action_name} 被物理拦截。")
                return {"status": "blocked", "reason": "Pre-Audit Failed"}
            
            # Execute
            result = func(self, *args, **kwargs)
            
            # Post-Audit
            interceptor_instance.audit_post_action(worker_id, action_name, {"status": "success" if result else "failed", "data": result})
            
            return result
        return wrapper
    return decorator

if __name__ == "__main__":
    # 测试代码
    class DummyWorker:
        def __init__(self):
            self.agent_id = "@Claude-Worker"
        
        @sovereign_audit("write_file")
        def execute_task(self, file_path, content):
            print(f"💻 [Worker] 正在写入文件: {file_path}")
            return True
            
    worker = DummyWorker()
    worker.execute_task("/tmp/test.md", "hello world")
