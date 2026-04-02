"""---
Type: DecisionReceipt
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [decision, receipt, proof, governance]
---"""
"""决策收据模块 - 生成和验证决策凭证"""

from typing import Dict, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json


@dataclass
class DecisionReceipt:
    receipt_id: str
    decision_id: str
    timestamp: datetime
    decision_hash: str
    signature: Optional[str] = None


class DecisionReceiptManager:
    """决策收据管理器"""
    
    def __init__(self):
        self._receipts: Dict[str, DecisionReceipt] = {}
    
    def create_receipt(
        self,
        decision_id: str,
        decision_data: Dict[str, Any]
    ) -> DecisionReceipt:
        """创建收据"""
        generator = DecisionReceiptGenerator()
        receipt = generator.generate_receipt(decision_id, decision_data)
        self._receipts[receipt.receipt_id] = receipt
        return receipt
    
    def get_receipt(self, receipt_id: str) -> Optional[DecisionReceipt]:
        """获取收据"""
        return self._receipts.get(receipt_id)
    
    def verify_receipt(
        self,
        receipt_id: str,
        decision_data: Dict[str, Any]
    ) -> bool:
        """验证收据"""
        receipt = self._receipts.get(receipt_id)
        if not receipt:
            return False
        generator = DecisionReceiptGenerator()
        return generator.verify_receipt(receipt, decision_data)


class DecisionReceiptGenerator:
    """决策收据生成器"""
    
    def generate_receipt(
        self,
        decision_id: str,
        decision_data: Dict[str, Any]
    ) -> DecisionReceipt:
        """生成决策收据"""
        # 计算决策哈希
        data_str = json.dumps(decision_data, sort_keys=True)
        decision_hash = hashlib.sha256(data_str.encode()).hexdigest()[:16]
        
        # 生成收据ID
        receipt_input = f"{decision_id}:{decision_hash}:{datetime.utcnow().isoformat()}"
        receipt_id = hashlib.sha256(receipt_input.encode()).hexdigest()[:16]
        
        return DecisionReceipt(
            receipt_id=receipt_id,
            decision_id=decision_id,
            timestamp=datetime.utcnow(),
            decision_hash=decision_hash
        )
    
    def verify_receipt(
        self,
        receipt: DecisionReceipt,
        decision_data: Dict[str, Any]
    ) -> bool:
        """验证收据有效性"""
        data_str = json.dumps(decision_data, sort_keys=True)
        expected_hash = hashlib.sha256(data_str.encode()).hexdigest()[:16]
        return receipt.decision_hash == expected_hash
