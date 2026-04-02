"""
---
Type: WebhookHandler
Layer: L3
Domain: D-Cloud
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [webhook, stripe, event, handler]
---

Stripe Webhook处理器

处理Stripe发送的事件通知，包括：
- 支付成功/失败
- 订阅状态变更
- 发票生成
- 退款处理
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional


class StripeEventType(str, Enum):
    """Stripe事件类型"""
    # 支付相关
    PAYMENT_INTENT_SUCCEEDED = "payment_intent.succeeded"
    PAYMENT_INTENT_PAYMENT_FAILED = "payment_intent.payment_failed"
    
    # 订阅相关
    CUSTOMER_SUBSCRIPTION_CREATED = "customer.subscription.created"
    CUSTOMER_SUBSCRIPTION_UPDATED = "customer.subscription.updated"
    CUSTOMER_SUBSCRIPTION_DELETED = "customer.subscription.deleted"
    
    # 发票相关
    INVOICE_CREATED = "invoice.created"
    INVOICE_PAID = "invoice.paid"
    INVOICE_PAYMENT_FAILED = "invoice.payment_failed"
    
    # 客户相关
    CUSTOMER_CREATED = "customer.created"
    CUSTOMER_UPDATED = "customer.updated"
    CUSTOMER_DELETED = "customer.deleted"


@dataclass
class WebhookEvent:
    """Webhook事件"""
    event_id: str
    event_type: StripeEventType
    timestamp: datetime
    data: Dict[str, Any]  # Stripe event data
    livemode: bool


class WebhookHandler:
    """Stripe Webhook处理器
    
    验证webhook签名，分发事件到对应的处理函数
    """
    
    def __init__(self, webhook_secret: Optional[str] = None):
        """初始化Webhook处理器
        
        Args:
            webhook_secret: Stripe webhook签名密钥
        """
        self.webhook_secret = webhook_secret or os.getenv("STRIPE_WEBHOOK_SECRET")
        self._handlers: Dict[StripeEventType, List[Callable]] = {}
    
    def register_handler(
        self,
        event_type: StripeEventType,
        handler: Callable[[WebhookEvent], None]
    ) -> None:
        """注册事件处理器
        
        Args:
            event_type: 要监听的事件类型
            handler: 处理函数，接收WebhookEvent参数
        """
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
    
    def verify_signature(
        self,
        payload: str,
        signature: str
    ) -> bool:
        """验证Stripe webhook签名
        
        Args:
            payload: 请求body（原始字符串）
            signature: Stripe-Signature header值
            
        Returns:
            签名是否有效
        """
        if not self.webhook_secret:
            raise ValueError("Webhook secret not configured")
        
        try:
            # 解析签名头
            timestamp, signature_hash = self._parse_signature_header(signature)
            
            # 构造签名payload
            signed_payload = f"{timestamp}.{payload}"
            
            # 计算期望的签名
            expected_signature = hmac.new(
                self.webhook_secret.encode(),
                signed_payload.encode(),
                hashlib.sha256
            ).hexdigest()
            
            # 比较签名（防止时序攻击）
            return hmac.compare_digest(signature_hash, expected_signature)
        except Exception:
            return False
    
    def handle_event(
        self,
        payload: str,
        signature: str
    ) -> Dict[str, Any]:
        """处理webhook事件
        
        Args:
            payload: 请求body
            signature: Stripe-Signature header
            
        Returns:
            处理结果
            
        Raises:
            ValueError: 签名验证失败
        """
        # 验证签名
        if not self.verify_signature(payload, signature):
            raise ValueError("Invalid webhook signature")
        
        # 解析事件
        event_data = json.loads(payload)
        event = WebhookEvent(
            event_id=event_data["id"],
            event_type=StripeEventType(event_data["type"]),
            timestamp=datetime.utcnow(),
            data=event_data["data"]["object"],
            livemode=event_data.get("livemode", False)
        )
        
        # 分发到处理器
        handlers = self._handlers.get(event.event_type, [])
        results = []
        
        for handler in handlers:
            try:
                handler(event)
                results.append({"handler": handler.__name__, "status": "success"})
            except Exception as e:
                results.append({
                    "handler": handler.__name__,
                    "status": "error",
                    "error": str(e)
                })
        
        return {
            "event_id": event.event_id,
            "event_type": event.event_type.value,
            "handlers_executed": len(handlers),
            "results": results
        }
    
    # ==================== 内置处理器 ====================
    
    def setup_default_handlers(self) -> None:
        """设置默认的事件处理器"""
        self.register_handler(
            StripeEventType.INVOICE_PAYMENT_FAILED,
            self._handle_payment_failed
        )
        self.register_handler(
            StripeEventType.CUSTOMER_SUBSCRIPTION_UPDATED,
            self._handle_subscription_updated
        )
        self.register_handler(
            StripeEventType.CUSTOMER_SUBSCRIPTION_DELETED,
            self._handle_subscription_deleted
        )
    
    def _handle_payment_failed(self, event: WebhookEvent) -> None:
        """处理支付失败
        
        - 通知客户
        - 标记订阅为past_due
        - 触发恢复流程
        """
        invoice = event.data
        customer_id = invoice.get("customer")
        subscription_id = invoice.get("subscription")
        
        # TODO: 实现通知逻辑
        print(f"Payment failed for customer {customer_id}, subscription {subscription_id}")
        
        # 可以在这里发送邮件通知、触发恢复流程等
    
    def _handle_subscription_updated(self, event: WebhookEvent) -> None:
        """处理订阅更新
        
        - 同步订阅状态到B-OS
        - 更新配额
        """
        subscription = event.data
        customer_id = subscription.get("customer")
        status = subscription.get("status")
        
        # TODO: 实现状态同步逻辑
        print(f"Subscription {subscription['id']} updated to status: {status}")
    
    def _handle_subscription_deleted(self, event: WebhookEvent) -> None:
        """处理订阅删除
        
        - 降级至免费套餐
        - 清理资源
        """
        subscription = event.data
        customer_id = subscription.get("customer")
        
        # TODO: 实现清理逻辑
        print(f"Subscription {subscription['id']} deleted for customer {customer_id}")
    
    # ==================== 工具方法 ====================
    
    def _parse_signature_header(self, signature: str) -> tuple:
        """解析Stripe签名头
        
        Returns:
            (timestamp, signature_hash)
        """
        parts = {}
        for part in signature.split(","):
            if "=" in part:
                key, value = part.split("=", 1)
                parts[key.strip()] = value.strip()
        
        timestamp = parts.get("t")
        signature_hash = parts.get("v1")
        
        if not timestamp or not signature_hash:
            raise ValueError("Invalid signature header format")
        
        return timestamp, signature_hash


# ==================== FastAPI集成示例 ====================

"""
# 在FastAPI应用中使用示例

from fastapi import FastAPI, Request, HTTPException
from organs.D_Cloud.organs.billing.webhook_handler import WebhookHandler

app = FastAPI()
handler = WebhookHandler()
handler.setup_default_handlers()

@app.post("/webhooks/stripe")
async def stripe_webhook(request: Request):
    payload = await request.body()
    signature = request.headers.get("stripe-signature")
    
    try:
        result = handler.handle_event(payload.decode(), signature)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
"""
