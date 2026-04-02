---
Type: BillGenerator
Layer: L3
Domain: D-Cloud
Status: ACTIVE
Updated: 2026-03-31
Authority: 2
Compiled-From: []
Keywords: [billing, invoice, pdf, generator, monthly]
---
"""账单生成器

生成月度账单、导出PDF账单等功能
"""

import uuid
import sqlite3
import json
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Optional, Dict, Any
from pathlib import Path
from io import BytesIO

from .models import Bill, BillDetails, UsageReport, BillStatus, TenantSubscription
from .pricing import PricingModel
from .usage_tracker import UsageTracker


class BillGenerator:
    """账单生成器
    
    管理账单的生成、存储、查询和导出
    
    Attributes:
        db_path: 数据库文件路径
        usage_tracker: 使用量追踪器实例
    """
    
    def __init__(
        self, 
        db_path: Optional[str] = None,
        usage_tracker: Optional[UsageTracker] = None
    ):
        """初始化账单生成器
        
        Args:
            db_path: 数据库文件路径
            usage_tracker: 使用量追踪器实例
        """
        if db_path is None:
            db_path = "data/db/billing_bills.db"
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = None
        self.usage_tracker = usage_tracker or UsageTracker()
        self._init_db()
    
    def _get_conn(self) -> sqlite3.Connection:
        """获取数据库连接"""
        if self._conn is None:
            self._conn = sqlite3.connect(str(self.db_path))
            self._conn.row_factory = sqlite3.Row
        return self._conn
    
    def _init_db(self):
        """初始化数据库表"""
        conn = self._get_conn()
        
        # 账单表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bills (
                bill_id TEXT PRIMARY KEY,
                tenant_id TEXT NOT NULL,
                tier TEXT NOT NULL,
                period_start TEXT NOT NULL,
                period_end TEXT NOT NULL,
                base_cost TEXT NOT NULL,
                overage_cost TEXT NOT NULL,
                total_cost TEXT NOT NULL,
                status TEXT NOT NULL,
                line_items TEXT NOT NULL,
                created_at TEXT NOT NULL,
                paid_at TEXT
            )
        """)
        
        # 租户订阅表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tenant_subscriptions (
                tenant_id TEXT PRIMARY KEY,
                tier TEXT NOT NULL,
                started_at TEXT NOT NULL,
                billing_day INTEGER DEFAULT 1,
                auto_renew INTEGER DEFAULT 1,
                status TEXT DEFAULT 'active'
            )
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_bills_tenant 
            ON bills(tenant_id)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_bills_period 
            ON bills(period_start, period_end)
        """)
        
        conn.commit()
    
    async def generate_monthly_bill(
        self, 
        tenant_id: str,
        year: int,
        month: int,
        tier: Optional[str] = None
    ) -> Bill:
        """生成月度账单
        
        Args:
            tenant_id: 租户ID
            year: 年份
            month: 月份
            tier: 套餐类型，如不指定则从订阅中获取
            
        Returns:
            生成的账单
        """
        # 确定计费周期
        period_start = datetime(year, month, 1)
        if month == 12:
            period_end = datetime(year + 1, 1, 1) - timedelta(seconds=1)
        else:
            period_end = datetime(year, month + 1, 1) - timedelta(seconds=1)
        
        # 获取租户套餐
        if tier is None:
            tier = await self._get_tenant_tier(tenant_id)
        
        # 获取使用报告
        usage_report = await self.usage_tracker.get_usage_report(
            tenant_id, period_start, period_end
        )
        
        # 计算账单
        bill = PricingModel.calculate_cost(tier, usage_report)
        
        # 保存账单
        self._save_bill(bill)
        
        return bill
    
    async def _get_tenant_tier(self, tenant_id: str) -> str:
        """获取租户当前套餐"""
        conn = self._get_conn()
        cursor = conn.execute(
            "SELECT tier FROM tenant_subscriptions WHERE tenant_id = ?",
            (tenant_id,)
        )
        row = cursor.fetchone()
        if row:
            return row["tier"]
        return "free"  # 默认免费套餐
    
    def _save_bill(self, bill: Bill):
        """保存账单到数据库"""
        conn = self._get_conn()
        
        line_items_json = json.dumps([
            {
                "description": item.description,
                "quantity": item.quantity,
                "unit_price": str(item.unit_price),
                "amount": str(item.amount),
                "resource_type": item.resource_type
            }
            for item in bill.line_items
        ])
        
        conn.execute(
            """
            INSERT OR REPLACE INTO bills 
            (bill_id, tenant_id, tier, period_start, period_end, base_cost, 
             overage_cost, total_cost, status, line_items, created_at, paid_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                bill.bill_id,
                bill.tenant_id,
                bill.tier,
                bill.period_start.isoformat(),
                bill.period_end.isoformat(),
                str(bill.base_cost),
                str(bill.overage_cost),
                str(bill.total_cost),
                bill.status,
                line_items_json,
                bill.created_at.isoformat(),
                bill.paid_at.isoformat() if bill.paid_at else None
            )
        )
        conn.commit()
    
    async def get_bill(self, bill_id: str) -> Optional[Bill]:
        """获取账单
        
        Args:
            bill_id: 账单ID
            
        Returns:
            账单对象，不存在则返回None
        """
        conn = self._get_conn()
        cursor = conn.execute(
            "SELECT * FROM bills WHERE bill_id = ?",
            (bill_id,)
        )
        row = cursor.fetchone()
        
        if not row:
            return None
        
        return self._row_to_bill(row)
    
    async def get_bill_details(
        self, 
        bill_id: str
    ) -> Optional[BillDetails]:
        """获取账单详情
        
        Args:
            bill_id: 账单ID
            
        Returns:
            账单详情，包含账单、使用报告和套餐信息
        """
        bill = await self.get_bill(bill_id)
        if not bill:
            return None
        
        # 获取使用报告
        usage_report = await self.usage_tracker.get_usage_report(
            bill.tenant_id,
            bill.period_start,
            bill.period_end
        )
        
        # 获取套餐信息
        tier_info = PricingModel.get_tier_config(bill.tier)
        
        return BillDetails(
            bill=bill,
            usage_report=usage_report,
            tier_info={
                "name": bill.tier,
                **{
                    k: (float(v) if isinstance(v, Decimal) else v)
                    for k, v in tier_info.items()
                }
            }
        )
    
    async def get_tenant_bills(
        self,
        tenant_id: str,
        limit: int = 10,
        offset: int = 0
    ) -> List[Bill]:
        """获取租户账单列表
        
        Args:
            tenant_id: 租户ID
            limit: 返回数量限制
            offset: 偏移量
            
        Returns:
            账单列表
        """
        conn = self._get_conn()
        cursor = conn.execute(
            """
            SELECT * FROM bills 
            WHERE tenant_id = ? 
            ORDER BY period_start DESC 
            LIMIT ? OFFSET ?
            """,
            (tenant_id, limit, offset)
        )
        
        return [self._row_to_bill(row) for row in cursor.fetchall()]
    
    def _row_to_bill(self, row: sqlite3.Row) -> Bill:
        """将数据库行转换为Bill对象"""
        line_items = json.loads(row["line_items"])
        
        from .models import BillLineItem
        
        return Bill(
            bill_id=row["bill_id"],
            tenant_id=row["tenant_id"],
            tier=row["tier"],
            period_start=datetime.fromisoformat(row["period_start"]),
            period_end=datetime.fromisoformat(row["period_end"]),
            base_cost=Decimal(row["base_cost"]),
            overage_cost=Decimal(row["overage_cost"]),
            total_cost=Decimal(row["total_cost"]),
            status=row["status"],
            line_items=[
                BillLineItem(
                    description=item["description"],
                    quantity=item["quantity"],
                    unit_price=Decimal(item["unit_price"]),
                    amount=Decimal(item["amount"]),
                    resource_type=item.get("resource_type")
                )
                for item in line_items
            ],
            created_at=datetime.fromisoformat(row["created_at"]),
            paid_at=datetime.fromisoformat(row["paid_at"]) if row["paid_at"] else None
        )
    
    async def export_bill_pdf(self, bill_id: str) -> bytes:
        """导出PDF账单
        
        生成账单的PDF格式文件
        
        Args:
            bill_id: 账单ID
            
        Returns:
            PDF文件字节内容
            
        Note:
            当前版本生成简单的文本格式PDF，生产环境建议使用专业PDF库
        """
        bill_details = await self.get_bill_details(bill_id)
        if not bill_details:
            raise ValueError(f"Bill not found: {bill_id}")
        
        bill = bill_details.bill
        
        # 简单的PDF内容生成（文本格式）
        # 在实际生产环境中，应使用 reportlab 或其他专业PDF库
        content = self._generate_pdf_content(bill_details)
        
        return content.encode('utf-8')
    
    def _generate_pdf_content(self, bill_details: BillDetails) -> str:
        """生成PDF内容（文本格式）"""
        bill = bill_details.bill
        usage = bill_details.usage_report
        tier = bill_details.tier_info
        
        lines = [
            "=" * 60,
            "B-OS Cloud 账单".center(60),
            "=" * 60,
            "",
            f"账单编号: {bill.bill_id}",
            f"租户ID: {bill.tenant_id}",
            f"计费周期: {bill.period_start.strftime('%Y-%m-%d')} 至 {bill.period_end.strftime('%Y-%m-%d')}",
            f"套餐类型: {bill.tier.title()}",
            f"账单状态: {bill.status.upper()}",
            "",
            "-" * 60,
            "费用明细",
            "-" * 60,
        ]
        
        for item in bill.line_items:
            lines.append(f"{item.description:<40} ${item.amount:>10.2f}")
        
        lines.extend([
            "-" * 60,
            f"{'基础费用:':<40} ${bill.base_cost:>10.2f}",
            f"{'超额费用:':<40} ${bill.overage_cost:>10.2f}",
            "=" * 60,
            f"{'总计:':<40} ${bill.total_cost:>10.2f}",
            "=" * 60,
            "",
            "-" * 60,
            "使用详情",
            "-" * 60,
            f"计算时间: {usage.compute_hours:.2f} 小时 (包含: {tier['included_compute_hours']} 小时)",
            f"存储使用: {usage.storage_gb:.2f} GB (包含: {tier['included_storage_gb']} GB)",
            f"API调用: {usage.api_calls:,} 次 (包含: {tier['included_api_calls']:,} 次)",
            "",
            "=" * 60,
            "感谢您的使用！",
            "=" * 60,
        ])
        
        return "\n".join(lines)
    
    async def mark_bill_paid(self, bill_id: str) -> Bill:
        """标记账单为已支付
        
        Args:
            bill_id: 账单ID
            
        Returns:
            更新后的账单
        """
        conn = self._get_conn()
        paid_at = datetime.utcnow()
        
        conn.execute(
            "UPDATE bills SET status = ?, paid_at = ? WHERE bill_id = ?",
            (BillStatus.PAID, paid_at.isoformat(), bill_id)
        )
        conn.commit()
        
        return await self.get_bill(bill_id)
    
    async def update_tenant_subscription(
        self,
        tenant_id: str,
        tier: str,
        billing_day: int = 1,
        auto_renew: bool = True
    ) -> TenantSubscription:
        """更新租户订阅
        
        Args:
            tenant_id: 租户ID
            tier: 套餐类型
            billing_day: 账单日
            auto_renew: 是否自动续费
            
        Returns:
            更新后的订阅信息
        """
        conn = self._get_conn()
        started_at = datetime.utcnow()
        
        conn.execute(
            """
            INSERT OR REPLACE INTO tenant_subscriptions 
            (tenant_id, tier, started_at, billing_day, auto_renew, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                tenant_id,
                tier,
                started_at.isoformat(),
                billing_day,
                1 if auto_renew else 0,
                "active"
            )
        )
        conn.commit()
        
        return TenantSubscription(
            tenant_id=tenant_id,
            tier=tier,
            started_at=started_at,
            billing_day=billing_day,
            auto_renew=auto_renew,
            status="active"
        )
    
    async def get_tenant_subscription(
        self,
        tenant_id: str
    ) -> Optional[TenantSubscription]:
        """获取租户订阅信息
        
        Args:
            tenant_id: 租户ID
            
        Returns:
            订阅信息，不存在则返回None
        """
        conn = self._get_conn()
        cursor = conn.execute(
            "SELECT * FROM tenant_subscriptions WHERE tenant_id = ?",
            (tenant_id,)
        )
        row = cursor.fetchone()
        
        if not row:
            return None
        
        return TenantSubscription(
            tenant_id=row["tenant_id"],
            tier=row["tier"],
            started_at=datetime.fromisoformat(row["started_at"]),
            billing_day=row["billing_day"],
            auto_renew=bool(row["auto_renew"]),
            status=row["status"]
        )
    
    def close(self):
        """关闭数据库连接"""
        if self._conn:
            self._conn.close()
            self._conn = None
        if self.usage_tracker:
            self.usage_tracker.close()
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        self.close()
        return False
