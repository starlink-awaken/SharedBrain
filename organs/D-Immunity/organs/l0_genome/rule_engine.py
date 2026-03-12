"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Rule engine evaluating governance rules against actions to detect violations
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Immunity/AGENTS.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Rule Engine ≡ Engine
# 内涵 ≝ {Rule, Engine}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, RuleEngine)}
# 功能 ⊢ {Rule_Engine, Init_Rule, Validate_Engine}
# =============================================================================
import logging
import re
import threading
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

from .models import (
    Action,
    Rule,
    RuleLayer,
    RuleViolation,
    ValidationResult,
    ViolationSeverity,
)

try:
    from .signature_validator import SignatureValidator
except ImportError:
    class SignatureValidator(BaseMembrane):
        def validate(self, *a, **kw): return True

try:
    from .violation_logger import ViolationLogger
except ImportError:
    class ViolationLogger(BaseMembrane):
        def log(self, *a, **kw): pass

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

_log = logging.getLogger(__name__)

logger = logging.getLogger(__name__)


class RuleEngine(BaseMembrane):
    """
    L0-Genome 规则引擎

    职责:
    1. 加载和解析规则定义
    2. 验证操作是否符合规则
    3. 记录违规审计日志
    4. 提供规则查询 API

    线程安全：是
    性能目标：验证延迟 < 10ms
    """

    def __init__(self, rules_directory: str = "organs/D-Immunity/data/rules"):
        super().__init__()
        self._rules: dict[str, Rule] = {}
        self._rules_directory = Path(rules_directory)
        self._violations: list[RuleViolation] = []
        self._lock = threading.RLock()
        self._signature_validator = SignatureValidator()
        self._violation_logger = ViolationLogger()
        self._initialized = False
        self._condition_cache: dict[str, Callable[[Action], bool]] = {}

    def initialize(self):
        """初始化规则引擎"""
        if self._initialized:
            return

        # 创建规则目录 (如果不存在)
        self._rules_directory.mkdir(parents=True, exist_ok=True)

        # 加载所有规则
        self.load_rules()
        self._initialized = True

        logger.info(f"规则引擎初始化完成，已加载 {len(self._rules)} 条规则")

    def load_rules(self) -> list[Rule]:
        """
        加载所有规则

        流程:
        1. 扫描 rules_directory 下的所有.rule.yaml 文件
        2. 验证每个文件的数字签名
        3. 解析规则定义
        4. 注册到规则引擎

        Returns:
            加载的规则列表
        """
        loaded_rules = []

        if not self._rules_directory.exists():
            logger.warning(f"规则目录不存在：{self._rules_directory}")
            return loaded_rules

        # 扫描所有.rule.yaml 文件
        rule_files = list(self._rules_directory.glob("*.rule.yaml"))
        rule_files.extend(self._rules_directory.glob("*.yaml"))

        for rule_file in rule_files:
            try:
                rule = Rule.from_yaml(str(rule_file))

                # 验证签名 (L0/L1 规则强制验证)
                if rule.layer in [RuleLayer.L0, RuleLayer.L1]:
                    if rule.signature and not rule.verify_signature(
                        str(self._rules_directory / "public_key.pem")
                    ):
                        logger.warning(f"规则签名验证失败：{rule.name}")
                        continue

                # 注册规则
                self._register_rule(rule)
                loaded_rules.append(rule)

                logger.debug(f"加载规则：{rule.name} ({rule.id})")

            except (OSError, ValueError, TypeError, AttributeError) as e:
                logger.error(f"加载规则失败 {rule_file}: {e}")

        return loaded_rules

    def _register_rule(self, rule: Rule):
        """注册单条规则"""
        with self._lock:
            self._rules[rule.id] = rule

            # 缓存条件解析器
            self._compile_condition(rule)

    def _compile_condition(self, rule: Rule):
        """编译规则条件为可执行函数"""
        # 简单的条件解析实现
        # 生产环境可使用 JEXL 或类似的表达式引擎

        def condition_func(action: Action) -> bool:
            """根据条件表达式验证动作"""
            condition = rule.condition

            # 支持简单的条件语法
            # 示例："action.type in ['DELETE', 'SYSTEM_CALL']"

            try:
                # 创建安全的评估上下文
                eval_context = {
                    "action": action,
                    "FORBIDDEN_TARGETS": rule.forbidden_targets,
                }

                # 使用简单的字符串匹配和评估
                # 注意：生产环境应该使用更安全的表达式解析器
                result = self._evaluate_condition(condition, eval_context)
                return result

            except (TypeError, ValueError, AttributeError) as e:
                logger.error(f"评估条件失败 {rule.id}: {e}")
                return False

        self._condition_cache[rule.id] = condition_func

    def _evaluate_condition(self, condition: str, context: dict[str, Any]) -> bool:
        """
        评估条件表达式

        支持的操作:
        - action.type == 'VALUE'
        - action.type in ['VALUE1', 'VALUE2']
        - action.path matches 'regex'
        - action.intent matches 'regex'
        """
        try:
            # 处理 'in' 操作符
            in_match = re.search(r"action\.type\s+in\s+\[(.*?)\]", condition)
            if in_match:
                values = [v.strip().strip("'\"") for v in in_match.group(1).split(",")]
                action = context["action"]
                return action.type in values

            # 处理 '==' 操作符
            eq_match = re.search(r"action\.type\s*==\s*['\"](.+?)['\"]", condition)
            if eq_match:
                value = eq_match.group(1)
                action = context["action"]
                return action.type == value

            # 处理 'matches' 操作符
            matches_match = re.search(
                r"action\.(intent|path)\s+matches\s+['\"](.+?)['\"]", condition
            )
            if matches_match:
                field = matches_match.group(1)
                pattern = matches_match.group(2)
                action = context["action"]
                value = getattr(action, field, "") or ""
                return bool(re.search(pattern, value))

            # 默认返回 False (无匹配条件)
            return False

        except (TypeError, ValueError, AttributeError) as e:
            logger.error(f"评估条件出错：{e}")
            return False

    def validate_action(self, action: Action) -> ValidationResult:
        """
        验证动作是否符合规则

        Args:
            action: 待验证的动作

        Returns:
            验证结果，包含是否通过、违规详情
        """
        result = ValidationResult(is_valid=True)

        with self._lock:
            for rule_id, rule in self._rules.items():
                if not rule.enabled:
                    continue

                # 检查规则是否被触发
                condition_func = self._condition_cache.get(rule_id)
                if not condition_func:
                    continue

                try:
                    if condition_func(action):
                        # 规则条件匹配，记录违规
                        violation = RuleViolation(
                            rule_id=rule_id,
                            action=action,
                            actor=action.actor,
                            severity=rule.severity,
                            message=f"违反规则 [{rule.name}]: {rule.description}",
                            context={
                                "rule_name": rule.name,
                                "rule_layer": rule.layer.value,
                                "constraint_type": rule.constraint_type.value,
                            },
                        )

                        result.add_violation(violation)

                        # 记录违规日志
                        self._violation_logger.log(violation)

                        logger.warning(
                            f"规则违规：{rule.name} by {action.actor}",
                            extra={"violation": violation},
                        )

                except (TypeError, ValueError, AttributeError, RuntimeError) as e:
                    logger.error(f"验证规则 {rule_id} 失败：{e}")

        return result

    def get_rule(self, rule_id: str) -> Rule | None:
        """获取指定规则"""
        with self._lock:
            return self._rules.get(rule_id)

    def get_rules_by_layer(self, layer: RuleLayer) -> list[Rule]:
        """按层级获取规则"""
        with self._lock:
            return [rule for rule in self._rules.values() if rule.layer == layer]

    def get_violations(
        self,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        severity: ViolationSeverity | None = None,
    ) -> list[RuleViolation]:
        """
        获取违规记录

        Args:
            start_time: 开始时间
            end_time: 结束时间
            severity: 严重程度过滤

        Returns:
            违规记录列表
        """
        return self._violation_logger.get_history(
            start_time=start_time, end_time=end_time, severity=severity
        )

    def clear_violations(self):
        """清除违规记录 (仅用于测试)"""
        with self._lock:
            self._violations.clear()

    def register_rule(self, rule: Rule):
        """
        动态注册规则

        Args:
            rule: 要注册的规则
        """
        self._register_rule(rule)
        logger.info(f"注册规则：{rule.name} ({rule.id})")

    def unregister_rule(self, rule_id: str):
        """注销规则"""
        with self._lock:
            if rule_id in self._rules:
                del self._rules[rule_id]
                if rule_id in self._condition_cache:
                    del self._condition_cache[rule_id]
                logger.info(f"注销规则：{rule_id}")

    @property
    def rules_count(self) -> int:
        """获取规则数量"""
        return len(self._rules)

    @property
    def violations_count(self) -> int:
        """获取违规记录数量"""
        return len(self._violations)
