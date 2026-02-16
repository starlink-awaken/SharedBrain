# -*- coding: utf-8 -*-
"""
RuleEvaluator - 规则评估器

加载并执行 YAML 规则配置
支持 layer_flow、derivation、bootstrap、coverage 等约束类型
"""

from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from enum import Enum
import yaml


class Severity(Enum):
    """严重级别"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class Violation:
    """违规记录"""
    rule_id: str
    rule_name: str
    message: str
    severity: str
    source: Optional[str] = None
    target: Optional[str] = None
    layer: Optional[str] = None
    details: Optional[Dict] = None


@dataclass
class EvaluationResult:
    """评估结果"""
    total_rules: int
    violation_count: int
    violations: List[Violation]
    passed: bool
    blocked: bool


class RuleEvaluator:
    """规则评估器"""

    def __init__(self, rules_dir: Path, graph_loader=None):
        """
        初始化评估器

        Args:
            rules_dir: rules/ 目录路径
            graph_loader: GraphLoader 实例（可选）
        """
        self.rules_dir = Path(rules_dir)
        self.graph_loader = graph_loader
        self.rules = self._load_rules()

    def _load_rules(self) -> Dict:
        """加载所有规则文件"""
        rules = {}
        if not self.rules_dir.exists():
            return rules

        for yaml_file in self.rules_dir.glob("*.yaml"):
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    rules[yaml_file.stem] = data
            except Exception as e:
                print(f"Warning: Failed to load {yaml_file}: {e}")

        return rules

    def reload_rules(self):
        """重新加载规则"""
        self.rules = self._load_rules()

    def evaluate(self, target: str = None, rule_filter: List[str] = None) -> EvaluationResult:
        """
        执行约束检查

        Args:
            target: 目标节点（可选）
            rule_filter: 规则文件过滤列表（可选）

        Returns:
            EvaluationResult 对象
        """
        violations = []
        total_rules = 0

        # 遍历所有规则
        for rule_name, rule_data in self.rules.items():
            # 规则过滤
            if rule_filter and rule_name not in rule_filter:
                continue

            rules_list = rule_data.get("rules", [])
            total_rules += len(rules_list)

            for rule in rules_list:
                # 检查规则是否启用
                if not rule.get("enabled", True):
                    continue

                # 执行规则检查
                results = self._evaluate_rule(rule, target)
                violations.extend(results)

        # 判断是否阻断
        blocked = any(v.severity == "critical" for v in violations)

        return EvaluationResult(
            total_rules=total_rules,
            violation_count=len(violations),
            violations=violations,
            passed=len(violations) == 0,
            blocked=blocked
        )

    def _evaluate_rule(self, rule: Dict, target: str = None) -> List[Violation]:
        """评估单条规则"""
        condition = rule.get("condition", {})
        condition_type = condition.get("type")

        if condition_type == "layer_flow":
            return self._check_layer_flow(rule, target)
        elif condition_type == "layer_jump":
            return self._check_layer_jump(rule, target)
        elif condition_type == "derivation":
            return self._check_derivation(rule, target)
        elif condition_type == "bootstrap":
            return self._check_bootstrap(rule)
        elif condition_type == "coverage":
            return self._check_coverage(rule)
        elif condition_type == "pattern":
            return self._check_pattern(rule, target)
        elif condition_type == "exemption":
            return self._check_exemption(rule, target)

        return []

    def _check_layer_flow(self, rule: Dict, target: str = None) -> List[Violation]:
        """检查层级流向"""
        violations = []
        condition = rule.get("condition", {})
        pattern = condition.get("pattern", "")
        direction = condition.get("direction", "forward")

        # 获取豁免配置
        exemptions = rule.get("exemptions", [])

        if not self.graph_loader:
            return violations

        try:
            edges = self.graph_loader.get_edges(node=target)
        except Exception:
            return violations

        # 解析模式，如 "L0→L3"
        if '→' in pattern:
            src_pattern, tgt_pattern = pattern.split('→')

            for edge in edges:
                flow = edge.layer_flow
                if '→' not in flow:
                    continue

                src_layer, tgt_layer = flow.split('→')

                # 检查豁免
                if self._is_exempted(edge.source, exemptions):
                    continue

                # 正向检查：src → target
                if direction == "forward":
                    if self._match_layer(src_layer, src_pattern) and self._match_layer(tgt_layer, tgt_pattern):
                        violations.append(Violation(
                            rule_id=rule["id"],
                            rule_name=rule["name"],
                            message=rule.get("action", {}).get("message", "Layer flow violation"),
                            severity=rule.get("severity", "high"),
                            source=edge.source,
                            target=edge.target,
                            layer=src_layer,
                            details={"flow": flow, "pattern": pattern}
                        ))

                # 反向检查：禁止低层级依赖高层级 (L3→L0)
                elif direction == "reverse":
                    # pattern = "L3→L0" 意思是禁止 L3 指向 L0
                    # 检查边的 layer_flow 是否等于 pattern
                    if self._match_layer(src_layer, src_pattern) and self._match_layer(tgt_layer, tgt_pattern):
                        violations.append(Violation(
                            rule_id=rule["id"],
                            rule_name=rule["name"],
                            message=rule.get("action", {}).get("message", "Reverse layer flow violation"),
                            severity=rule.get("severity", "critical"),
                            source=edge.source,
                            target=edge.target,
                            layer=src_layer,
                            details={"flow": flow, "pattern": pattern}
                        ))

        return violations

    def _is_exempted(self, source: str, exemptions: List[Dict]) -> bool:
        """检查源是否豁免"""
        if not exemptions:
            return False

        for exemption in exemptions:
            # 精确匹配
            if "source" in exemption:
                if source == exemption["source"]:
                    return True
            # 模式匹配
            if "source_pattern" in exemption:
                import fnmatch
                if fnmatch.fnmatch(source, exemption["source_pattern"]):
                    return True

        return False

    def _match_layer(self, layer: str, pattern: str) -> bool:
        """匹配层级模式"""
        if pattern == "*":
            return True
        if pattern.endswith("*"):
            prefix = pattern[:-1]
            return layer.startswith(prefix)
        return layer == pattern

    def _check_derivation(self, rule: Dict, target: str = None) -> List[Violation]:
        """检查推导关系"""
        # TODO: 实现推导关系检查
        # 需要结合 Deriver 类实现
        return []

    def _check_bootstrap(self, rule: Dict) -> List[Violation]:
        """检查 Bootstrap 闭环"""
        # TODO: 实现闭环检测
        return []

    def _check_coverage(self, rule: Dict) -> List[Violation]:
        """检查覆盖度"""
        # TODO: 实现 Protocol-T 覆盖度检查
        return []

    def _check_layer_jump(self, rule: Dict, target: str = None) -> List[Violation]:
        """检查层级跳跃"""
        violations = []
        condition = rule.get("condition", {})
        pattern = condition.get("pattern", "")
        max_gap = condition.get("max_gap", 2)

        if not self.graph_loader:
            return violations

        layer_order = {'L-2': 0, 'L-1': 1, 'L0': 2, 'L1': 3, 'L2': 4, 'L3': 5, 'L4': 6}

        try:
            edges = self.graph_loader.get_edges(node=target)
        except Exception:
            return violations

        # 解析模式，如 "L0→L4"
        if '→' in pattern:
            src_pattern, tgt_pattern = pattern.split('→')

            for edge in edges:
                flow = edge.layer_flow
                if '→' not in flow:
                    continue

                src_layer, tgt_layer = flow.split('→')

                # 检查是否匹配源和目标层级
                if self._match_layer(src_layer, src_pattern) and self._match_layer(tgt_layer, tgt_pattern):
                    src_rank = layer_order.get(src_layer, 6)
                    tgt_rank = layer_order.get(tgt_layer, 6)
                    gap = abs(tgt_rank - src_rank)

                    if gap > max_gap:
                        violations.append(Violation(
                            rule_id=rule["id"],
                            rule_name=rule["name"],
                            message=rule.get("action", {}).get("message", f"Layer jump exceeds {max_gap}"),
                            severity=rule.get("severity", "high"),
                            source=edge.source,
                            target=edge.target,
                            layer=f"{src_layer}→{tgt_layer}",
                            details={"gap": gap, "max_gap": max_gap}
                        ))

        return violations

    def _check_pattern(self, rule: Dict, target: str = None) -> List[Violation]:
        """检查模式匹配"""
        violations = []
        condition = rule.get("condition", {})
        pattern = condition.get("pattern", "")

        if not target:
            return violations

        import re
        try:
            if not re.match(pattern, target):
                violations.append(Violation(
                    rule_id=rule["id"],
                    rule_name=rule["name"],
                    message=rule.get("action", {}).get("message", "Pattern mismatch"),
                    severity=rule.get("severity", "medium"),
                    source=target
                ))
        except re.error as e:
            print(f"Warning: Invalid regex pattern: {pattern}, {e}")

        return violations

    def _check_exemption(self, rule: Dict, target: str = None) -> List[Violation]:
        """检查豁免说明"""
        # TODO: 实现豁免检查
        return []

    def get_available_rules(self) -> List[Dict]:
        """获取可用规则列表"""
        result = []
        for rule_name, rule_data in self.rules.items():
            layer = rule_data.get("layer", "unknown")
            rules_list = rule_data.get("rules", [])
            for r in rules_list:
                result.append({
                    "file": rule_name,
                    "id": r.get("id"),
                    "name": r.get("name"),
                    "layer": layer,
                    "severity": r.get("severity"),
                    "enabled": r.get("enabled", True)
                })
        return result


def main():
    """CLI 测试入口"""
    import argparse

    parser = argparse.ArgumentParser(description="RuleEvaluator CLI")
    parser.add_argument("--rules-dir", type=str, help="Rules directory path")
    parser.add_argument("--target", type=str, help="Target node")
    parser.add_argument("--rules", nargs="+", help="Specific rule files")
    parser.add_argument("--list", action="store_true", help="List available rules")

    args = parser.parse_args()

    # 初始化
    rules_dir = Path(args.rules_dir) if args.rules_dir else Path(__file__).parent.parent / "rules"

    if args.list:
        evaluator = RuleEvaluator(rules_dir)
        rules = evaluator.get_available_rules()
        print("=== Available Rules ===")
        for r in rules:
            status = "✓" if r["enabled"] else "✗"
            print(f"  {status} [{r['file']}] {r['id']}: {r['name']} ({r['severity']})")
    else:
        evaluator = RuleEvaluator(rules_dir)
        result = evaluator.evaluate(target=args.target, rule_filter=args.rules)

        print("=== Evaluation Result ===")
        print(f"  Total Rules: {result.total_rules}")
        print(f"  Violations: {result.violation_count}")
        print(f"  Passed: {result.passed}")
        print(f"  Blocked: {result.blocked}")

        if result.violations:
            print("\n=== Violations ===")
            for v in result.violations:
                print(f"  [{v.severity.upper()}] {v.rule_id}: {v.message}")
                if v.source:
                    print(f"    Source: {v.source}")
                if v.target:
                    print(f"    Target: {v.target}")


if __name__ == "__main__":
    main()
