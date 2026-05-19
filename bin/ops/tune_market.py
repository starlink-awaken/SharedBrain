"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Ops
Summary: 'MarketTuner: Automated parameter search for Hive Market optimization.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tune Market ≡ Module
# 内涵 ≝ {Tune, Market}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TuneMarket)}
# 功能 ⊢ {Tune_Market, Init_Tune, Validate_Market}
# =============================================================================


import asyncio
import logging
from typing import Any

from nucleus.Z_Core.L0_Genome.market_config import get_market_config
from tests.stress.test_omega_hive_optimization import run_optimization_test

_log = logging.getLogger(__name__)

class TerminalColors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

class MarketTuner:
    """
    [TRK-040] 市场调优器 (MarketTuner)
    通过对 epsilon 和权重进行网格搜索，找到最平衡的参数组合。
    """

    def calculate_gini(self, winners: list[int]) -> float:
        """
        计算基尼系数 (Gini Coefficient) 以衡量获胜分布的不平等程度。
        0.0 = 绝对公平 (每个人胜率相同)
        1.0 = 绝对不公 (只有一个人赢得所有任务)
        """
        if not winners or sum(winners) == 0:
            return 0.0

        data = sorted(winners)
        n = len(data)
        if n == 0: return 0.0

        total_sum = sum(data)

        # Gini = (2 * sum(i * yi) / (n * sum(yi))) - (n + 1) / n
        weighted_sum = sum((i + 1) * yi for i, yi in enumerate(data))

        gini = (2.0 * weighted_sum) / (n * total_sum) - (n + 1.0) / n
        return round(gini, 3)

    async def run_sweep(self, iterations: int = 5) -> list[dict[str, Any]]:
        """
        运行参数扫描。
        """
        config = get_market_config()
        results = []

        # 预定义的探索点
        points = [
            {"epsilon": 0.05, "weight_price": 0.3},
            {"epsilon": 0.10, "weight_price": 0.4},
            {"epsilon": 0.15, "weight_price": 0.5},
        ]

        for p in points[:iterations]:
            _log.info("🧪 [Tuner] Testing point: %s", p)

            # 1. 设置配置
            config.epsilon = p["epsilon"]
            config.weight_price = p["weight_price"]
            config.weight_reputation = 1.0 - p["weight_price"] - config.weight_capability

            # 2. 运行压力测试
            win_map = await run_optimization_test(num_visions=10)

            # 3. 计算指标
            wins = list(win_map.values())
            gini = self.calculate_gini(wins)

            results.append({
                "params": p,
                "gini": gini,
                "win_distribution": win_map
            })

        # 排序寻找最佳结果 (Gini 最小)
        results.sort(key=lambda x: x["gini"])
        best = results[0]

        print(f"\n{TerminalColors.HEADER}🏆 TUNING COMPLETE{TerminalColors.END}")
        print("Recommended Parameters for Weighted Fairness:")
        print(f"  - Epsilon: {best['params']['epsilon']}")
        print(f"  - Price Weight: {best['params']['weight_price']}")
        print(f"  - Gini Coefficient: {best['gini']}")

        return results

if __name__ == "__main__":
    tuner = MarketTuner()
    asyncio.run(tuner.run_sweep())
