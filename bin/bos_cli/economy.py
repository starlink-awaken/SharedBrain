from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos economy — CLI surface for EU (Energy Unit) economy management."
Tags:
  - cli
  - economy
  - eu
  - energy-unit
  - nectar
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy ≡ Module
# 内涵 ≝ {Economy}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Economy)}
# 功能 ⊢ {Init_Economy, Execute_Economy, Validate_Economy}
# =============================================================================



# =============================================================================
# B-OS Economy CLI Surface
#
# Exposes EU (Energy Unit) economy management via CLI:
# - Balance queries and EU transfer operations
# - Nectar market interactions
# - Ledger inspection and monitoring
# - Economic governance operations
#
# Security: bos economy operations that modify state require daemon authentication.
# Read-only queries work offline when possible.
# =============================================================================
import argparse
import json
import sqlite3
from pathlib import Path
from typing import Any

import click

# ---------------------------------------------------------------------------
# Default DB paths — resolved relative to the project root (offline mode)
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Economy databases
_EU_LEDGER_DEFAULT = _PROJECT_ROOT / "data" / "db" / "economy" / "energy_ledger.db"
_NECTAR_MARKET_DEFAULT = _PROJECT_ROOT / "data" / "db" / "economy" / "nectar_market.db"
_REPUTATION_LEDGER_DEFAULT = _PROJECT_ROOT / "data" / "db" / "economy" / "reputation_ledger.db"


# ---------------------------------------------------------------------------
# Lightweight offline reader — reads SQLite directly, no daemon required
# ---------------------------------------------------------------------------


class _EconomyReader:
    """读取经济数据 - 直接从SQLite读取，无需守护进程"""

    def __init__(
        self,
        eu_ledger: Path = _EU_LEDGER_DEFAULT,
        nectar_db: Path = _NECTAR_MARKET_DEFAULT,
        reputation_db: Path = _REPUTATION_LEDGER_DEFAULT,
    ) -> None:
        self.eu_ledger = eu_ledger
        self.nectar_db = nectar_db
        self.reputation_db = reputation_db

    def _query(self, db: Path, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        """执行SQL查询并返回字典列表"""
        if not db.exists():
            return []
        try:
            conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            try:
                rows = conn.execute(sql, params).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()
        except sqlite3.OperationalError:
            return []

    # SQL injection prevention: allowed tables for dynamic queries
    _ALLOWED_TABLES = {"accounts", "transactions", "energy_ledger"}

    def _count(self, db: Path, table: str) -> int:
        if table not in self._ALLOWED_TABLES:
            raise ValueError(f"Table '{table}' not in allowed list: {self._ALLOWED_TABLES}")
        rows = self._query(db, f"SELECT COUNT(*) AS n FROM {table}")
        return int(rows[0]["n"]) if rows else 0

    def get_balance(self, account: str = "global") -> dict[str, Any]:
        """获取EU余额"""
        rows = self._query(
            self.eu_ledger,
            """
            SELECT account_id, balance, total_earned, total_consumed, last_updated
            FROM accounts
            WHERE account_id = ?
            """,
            (account,),
        )
        if rows:
            return rows[0]
        return {
            "account_id": account,
            "balance": 0,
            "total_earned": 0,
            "total_consumed": 0,
            "last_updated": None,
            "status": "not_found",
        }

    def get_ledger_stats(self) -> dict[str, Any]:
        """获取账本统计信息"""
        return {
            "eu_ledger_status": "available" if self.eu_ledger.exists() else "offline",
            "nectar_market_status": "available" if self.nectar_db.exists() else "offline",
            "reputation_ledger_status": "available" if self.reputation_db.exists() else "offline",
            "accounts_count": self._count(self.eu_ledger, "accounts")
            if self.eu_ledger.exists()
            else 0,
            "transactions_count": self._count(self.eu_ledger, "transactions")
            if self.eu_ledger.exists()
            else 0,
        }

    def get_recent_transactions(self, limit: int = 20) -> list[dict[str, Any]]:
        """获取最近的交易记录"""
        rows = self._query(
            self.eu_ledger,
            """
            SELECT tx_id, from_account, to_account, amount, timestamp, tx_type
            FROM transactions
            ORDER BY timestamp DESC
            LIMIT ?
            """,
            (limit,),
        )
        return rows

    def get_nectar_stats(self) -> dict[str, Any]:
        """获取Nectar市场统计"""
        rows = self._query(self.nectar_db, "SELECT COUNT(*) AS n FROM nectar_pool")  # noqa: S608
        pool_count = rows[0]["n"] if rows else 0

        rows = self._query(
            self.nectar_db,
            "SELECT SUM(amount) as total FROM nectar_pool",  # noqa: S608
        )
        total_nectar = rows[0]["total"] if rows and rows[0]["total"] else 0

        return {
            "nectar_pool_count": pool_count,
            "total_nectar": total_nectar,
            "exchange_rate": 10.0,  # Nectar ↔ EU = 10:1
        }

    def get_reputation_scores(self, limit: int = 20) -> list[dict[str, Any]]:
        """获取声望排行榜"""
        rows = self._query(
            self.reputation_db,
            """
            SELECT account_id, reputation_score, successful_tasks, failed_tasks
            FROM reputation
            ORDER BY reputation_score DESC
            LIMIT ?
            """,
            (limit,),
        )
        return rows

    def get_reputation_for_account(self, account: str) -> dict[str, Any]:
        """获取指定账户的声望信息"""
        rows = self._query(
            self.reputation_db,
            """
            SELECT account_id, reputation_score, successful_tasks, failed_tasks, last_updated
            FROM reputation
            WHERE account_id = ?
            """,
            (account,),
        )
        if rows:
            return rows[0]
        return {
            "account_id": account,
            "reputation_score": 0,
            "successful_tasks": 0,
            "failed_tasks": 0,
            "last_updated": None,
            "status": "not_found",
        }

    def get_amm_pools(self) -> list[dict[str, Any]]:
        """获取AMM资金池列表"""
        # 模拟 AMM 池数据 - 实际应从 bos://economy/amm/* 获取
        return [
            {
                "pool_id": "nectar-eu",
                "token_a": "NECTAR",
                "token_b": "EU",
                "reserve_a": 1000000,
                "reserve_b": 100000,
                "lp_tokens": 316227,
                "apy": 5.2,
            }
        ]

    def get_amm_pool_stats(self, pool_id: str) -> dict[str, Any]:
        """获取指定AMM池的统计信息"""
        pools = self.get_amm_pools()
        for pool in pools:
            if pool["pool_id"] == pool_id:
                return pool
        return {
            "pool_id": pool_id,
            "status": "not_found",
        }


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


def handle_economy_balance(args: argparse.Namespace) -> None:
    """查询EU余额

    显示指定账户的EU余额、累计获得和消耗统计。
    默认查询全局账户。
    """
    account: str = getattr(args, "account", "global")
    as_json: bool = getattr(args, "json", False)

    reader = _EconomyReader()
    balance = reader.get_balance(account)

    if as_json:
        click.echo(json.dumps(balance, indent=2, ensure_ascii=False))
        return

    click.echo(f"EU Balance: {account}")
    click.echo("=" * 40)
    click.echo(f"  余额 (Balance):     {balance.get('balance', 0)} EU")
    click.echo(f"  累计获得:          {balance.get('total_earned', 0)} EU")
    click.echo(f"  累计消耗:          {balance.get('total_consumed', 0)} EU")
    if balance.get("last_updated"):
        click.echo(f"  最后更新:          {balance['last_updated']}")


def handle_economy_ledger(args: argparse.Namespace) -> None:
    """查看EU账本

    显示最近的交易记录和账本统计信息。
    """
    limit: int = getattr(args, "limit", 20)
    as_json: bool = getattr(args, "json", False)

    reader = _EconomyReader()
    stats = reader.get_ledger_stats()
    transactions = reader.get_recent_transactions(limit)

    if as_json:
        click.echo(
            json.dumps(
                {
                    "stats": stats,
                    "transactions": transactions,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return

    # 显示统计
    click.echo("EU Ledger Statistics")
    click.echo("=" * 40)
    click.echo(f"  EU账本状态:       {stats['eu_ledger_status']}")
    click.echo(f"  账户数量:         {stats['accounts_count']}")
    click.echo(f"  交易数量:         {stats['transactions_count']}")
    click.echo()

    # 显示最近交易
    click.echo(f"Recent Transactions (Last {limit})")
    click.echo("-" * 60)

    if not transactions:
        click.echo("(no transactions yet)")
        return

    for tx in transactions:
        tx_id = tx.get("tx_id", "?")[:12]
        from_acc = tx.get("from_account", "?")
        to_acc = tx.get("to_account", "?")
        amount = tx.get("amount", 0)
        tx_type = tx.get("tx_type", "transfer")
        ts = tx.get("timestamp", "?")
        click.echo(f"  [{tx_id}] {from_acc} → {to_acc}: {amount} EU ({tx_type}) @ {ts}")


def handle_economy_monitor(args: argparse.Namespace) -> None:
    """EU使用监控

    实时显示EU使用情况和监控指标。
    """
    as_json: bool = getattr(args, "json", False)

    reader = _EconomyReader()

    # 获取各种统计数据
    balance = reader.get_balance()
    nectar_stats = reader.get_nectar_stats()
    reputation = reader.get_reputation_scores(limit=5)

    monitor_data = {
        "global_balance": balance,
        "nectar_market": nectar_stats,
        "top_reputation": reputation,
    }

    if as_json:
        click.echo(json.dumps(monitor_data, indent=2, ensure_ascii=False))
        return

    click.echo("EU Economy Monitor")
    click.echo("=" * 50)
    click.echo()
    click.echo("Global Balance:")
    click.echo(f"  余额:     {balance.get('balance', 0)} EU")
    click.echo(f"  已获得:   {balance.get('total_earned', 0)} EU")
    click.echo(f"  已消耗:   {balance.get('total_consumed', 0)} EU")
    click.echo()
    click.echo("Nectar Market:")
    click.echo(f"  池总数:   {nectar_stats['nectar_pool_count']}")
    click.echo(f"  总Nectar: {nectar_stats['total_nectar']}")
    click.echo(f"  汇率:     1 Nectar = {nectar_stats['exchange_rate']} EU")
    click.echo()
    click.echo("Top Reputation:")
    for i, r in enumerate(reputation[:5], 1):
        acc = r.get("account_id", "?")
        score = r.get("reputation_score", 0)
        success = r.get("successful_tasks", 0)
        failed = r.get("failed_tasks", 0)
        click.echo(f"  [{i}] {acc}: {score:.1f} ({success}✓ / {failed}✗)")


def handle_economy_stats(args: argparse.Namespace) -> None:
    """经济统计摘要

    显示经济系统的完整统计摘要。
    """
    as_json: bool = getattr(args, "json", False)

    reader = _EconomyReader()

    stats = reader.get_ledger_stats()
    nectar_stats = reader.get_nectar_stats()
    balance = reader.get_balance()

    summary = {
        **stats,
        "nectar_stats": nectar_stats,
        "global_balance": balance.get("balance", 0),
    }

    if as_json:
        click.echo(json.dumps(summary, indent=2, ensure_ascii=False))
        return

    click.echo("B-OS Economy Statistics Summary")
    click.echo("=" * 50)
    click.echo()
    click.echo("Database Status:")
    click.echo(f"  EU Ledger:        {stats['eu_ledger_status']}")
    click.echo(f"  Nectar Market:    {stats['nectar_market_status']}")
    click.echo(f"  Reputation:       {stats['reputation_ledger_status']}")
    click.echo()
    click.echo("Account & Transaction:")
    click.echo(f"  Total Accounts:   {stats['accounts_count']}")
    click.echo(f"  Total Transactions: {stats['transactions_count']}")
    click.echo()
    click.echo("Nectar Market:")
    click.echo(f"  Pool Count:       {nectar_stats['nectar_pool_count']}")
    click.echo(f"  Total Nectar:     {nectar_stats['total_nectar']}")
    click.echo(f"  Exchange Rate:    1 Nectar = {nectar_stats['exchange_rate']} EU")
    click.echo()
    click.echo("Global Economy:")
    click.echo(f"  EU Balance:       {balance.get('balance', 0)} EU")


def handle_economy_market(args: argparse.Namespace) -> None:
    """Nectar 市场状态

    显示 Nectar 市场的实时状态和统计数据。
    """
    as_json: bool = getattr(args, "json", False)

    reader = _EconomyReader()
    nectar_stats = reader.get_nectar_stats()

    market_data = {
        "market_status": "active",
        "nectar_stats": nectar_stats,
        "exchange_rate": nectar_stats.get("exchange_rate", 10.0),
    }

    if as_json:
        click.echo(json.dumps(market_data, indent=2, ensure_ascii=False))
        return

    click.echo("Nectar Market Status")
    click.echo("=" * 50)
    click.echo(f"  市场状态:         {market_data['market_status']}")
    click.echo(f"  池总数:           {nectar_stats['nectar_pool_count']}")
    click.echo(f"  总 Nectar:        {nectar_stats['total_nectar']}")
    click.echo(f"  汇率:             1 Nectar = {nectar_stats['exchange_rate']} EU")


def handle_economy_reputation(args: argparse.Namespace) -> None:
    """声誉系统

    管理和查询声誉分数。
    """
    reader = _EconomyReader()
    as_json: bool = getattr(args, "json", False)
    limit: int = getattr(args, "limit", 20)
    account: str | None = getattr(args, "account", None)

    if account:
        # 获取指定账户的声望
        rep = reader.get_reputation_for_account(account)
        if as_json:
            click.echo(json.dumps(rep, indent=2, ensure_ascii=False))
            return

        click.echo(f"Reputation: {account}")
        click.echo("=" * 40)
        click.echo(f"  声望分数:        {rep.get('reputation_score', 0)}")
        click.echo(f"  成功任务:        {rep.get('successful_tasks', 0)}")
        click.echo(f"  失败任务:        {rep.get('failed_tasks', 0)}")
        if rep.get("last_updated"):
            click.echo(f"  最后更新:        {rep['last_updated']}")
    else:
        # 显示排行榜
        top_rep = reader.get_reputation_scores(limit)
        if as_json:
            click.echo(json.dumps(top_rep, indent=2, ensure_ascii=False))
            return

        click.echo(f"Reputation Leaderboard (Top {limit})")
        click.echo("-" * 60)
        if not top_rep:
            click.echo("(no reputation data yet)")
            return

        for i, r in enumerate(top_rep, 1):
            acc = r.get("account_id", "?")
            score = r.get("reputation_score", 0)
            success = r.get("successful_tasks", 0)
            failed = r.get("failed_tasks", 0)
            click.echo(f"  [{i}] {acc}: {score:.1f} ({success}✓ / {failed}✗)")


def handle_economy_amm(args: argparse.Namespace) -> None:
    """AMM 交易

    管理自动做市商资金池和交易。
    """
    reader = _EconomyReader()
    as_json: bool = getattr(args, "json", False)
    pool_id: str | None = getattr(args, "pool", None)

    if pool_id:
        # 获取指定池的统计
        pool_stats = reader.get_amm_pool_stats(pool_id)
        if as_json:
            click.echo(json.dumps(pool_stats, indent=2, ensure_ascii=False))
            return

        click.echo(f"AMM Pool: {pool_id}")
        click.echo("=" * 40)
        if pool_stats.get("status") == "not_found":
            click.echo("  状态:             未找到")
            return

        click.echo(f"  交易对:           {pool_stats.get('token_a')} / {pool_stats.get('token_b')}")
        click.echo(f"  储备 A:           {pool_stats.get('reserve_a')}")
        click.echo(f"  储备 B:           {pool_stats.get('reserve_b')}")
        click.echo(f"  LP 代币:          {pool_stats.get('lp_tokens')}")
        click.echo(f"  APY:              {pool_stats.get('apy')}%")
    else:
        # 显示所有池
        pools = reader.get_amm_pools()
        if as_json:
            click.echo(json.dumps(pools, indent=2, ensure_ascii=False))
            return

        click.echo("AMM Pools")
        click.echo("-" * 60)
        if not pools:
            click.echo("(no AMM pools available)")
            return

        for pool in pools:
            pool_id_disp = pool.get("pool_id", "?")
            tokens = f"{pool.get('token_a', '?')}/{pool.get('token_b', '?')}"
            apy = pool.get("apy", 0)
            click.echo(f"  [{pool_id_disp}] {tokens} - APY: {apy}%")


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_economy_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    """Register `bos economy` subcommand group."""
    econ = subparsers.add_parser(
        "economy",
        help="Manage EU (Energy Unit) economy and Nectar market (offline + daemon)",
    )
    econ_sub = econ.add_subparsers(dest="economy_cmd", metavar="<command>")
    econ_sub.required = True

    # bos economy balance
    p_balance = econ_sub.add_parser("balance", help="查询EU账户余额")
    p_balance.add_argument(
        "--account",
        default="global",
        help="账户ID (默认: global)",
    )
    p_balance.add_argument("--json", action="store_true", help="JSON格式输出")
    p_balance.set_defaults(func=handle_economy_balance)

    # bos economy ledger
    p_ledger = econ_sub.add_parser("ledger", help="查看EU账本和交易记录")
    p_ledger.add_argument(
        "--limit",
        type=int,
        default=20,
        help="最大交易记录数",
    )
    p_ledger.add_argument("--json", action="store_true", help="JSON格式输出")
    p_ledger.set_defaults(func=handle_economy_ledger)

    # bos economy monitor
    p_monitor = econ_sub.add_parser("monitor", help="EU使用监控 - 实时显示EU使用情况")
    p_monitor.add_argument("--json", action="store_true", help="JSON格式输出")
    p_monitor.set_defaults(func=handle_economy_monitor)

    # bos economy stats
    p_stats = econ_sub.add_parser("stats", help="经济统计摘要")
    p_stats.add_argument("--json", action="store_true", help="JSON格式输出")
    p_stats.set_defaults(func=handle_economy_stats)

    # bos economy market
    p_market = econ_sub.add_parser("market", help="Nectar 市场状态")
    p_market.add_argument("--json", action="store_true", help="JSON格式输出")
    p_market.set_defaults(func=handle_economy_market)

    # bos economy reputation
    p_reputation = econ_sub.add_parser("reputation", help="声誉系统查询")
    p_reputation.add_argument(
        "--account",
        help="指定账户ID (不指定则显示排行榜)",
    )
    p_reputation.add_argument(
        "--limit",
        type=int,
        default=20,
        help="排行榜显示数量",
    )
    p_reputation.add_argument("--json", action="store_true", help="JSON格式输出")
    p_reputation.set_defaults(func=handle_economy_reputation)

    # bos economy amm
    p_amm = econ_sub.add_parser("amm", help="AMM 交易管理")
    p_amm.add_argument(
        "--pool",
        help="指定资金池ID (不指定则显示所有池)",
    )
    p_amm.add_argument("--json", action="store_true", help="JSON格式输出")
    p_amm.set_defaults(func=handle_economy_amm)
