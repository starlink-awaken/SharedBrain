#!/usr/bin/env python3
"""
Error Handling Best Practices Example

Demonstrates robust error handling patterns in B-OS.
"""

import asyncio
import sys
from pathlib import Path
from typing import Optional
from contextlib import asynccontextmanager

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.constants import LoggingConfig
from nucleus.Z_Microkernel.facades.state_facade import StateFacade

_log = LoggingConfig.setup_logging("error_handling_example")


class ErrorHandlingOrgan(BaseMembrane):
    """Demonstrates error handling patterns."""
    
    async def on_birth(self, config: dict = None):
        self.retry_count = 3
        self.retry_delay = 1.0
    
    # Pattern 1: Retry with exponential backoff
    async def retry_with_backoff(self, operation, max_retries: int = 3):
        """Execute operation with retry logic."""
        for attempt in range(max_retries):
            try:
                return await operation()
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                
                delay = (2 ** attempt) * self.retry_delay
                _log.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay}s...")
                await asyncio.sleep(delay)
    
    # Pattern 2: Graceful degradation
    async def fetch_data_with_fallback(self, key: str) -> Optional[dict]:
        """Fetch data with multiple fallback strategies."""
        # Try primary source
        try:
            result = await self.call_uri(
                "bos://D-Memory/retrieve",
                {"key": key}
            )
            if result.get("success"):
                return result["data"]
        except Exception as e:
            _log.warning(f"Primary fetch failed: {e}")
        
        # Try cache
        try:
            result = await self.call_uri(
                "bos://D-Memory/cache/get",
                {"key": key}
            )
            if result.get("success"):
                _log.info(f"Retrieved {key} from cache")
                return result["data"]
        except Exception:
            pass
        
        # Return default
        _log.warning(f"All fetch methods failed for {key}, returning default")
        return {"default": True, "key": key}
    
    # Pattern 3: Circuit breaker
    def __init__(self):
        super().__init__()
        self.failure_count = 0
        self.circuit_open = False
        self.circuit_threshold = 5
    
    async def call_with_circuit_breaker(self, operation):
        """Execute with circuit breaker pattern."""
        if self.circuit_open:
            raise Exception("Circuit breaker is OPEN")
        
        try:
            result = await operation()
            self.failure_count = 0  # Reset on success
            return result
        except Exception as e:
            self.failure_count += 1
            if self.failure_count >= self.circuit_threshold:
                self.circuit_open = True
                _log.error(f"Circuit breaker OPENED after {self.failure_count} failures")
            raise
    
    # Pattern 4: Transaction rollback
    @asynccontextmanager
    async def transaction(self):
        """Context manager for transactional operations."""
        committed = False
        operations = []
        
        try:
            yield operations
            committed = True
        except Exception:
            # Rollback all operations
            for op in reversed(operations):
                try:
                    await self._rollback_operation(op)
                except Exception as e:
                    _log.error(f"Rollback failed: {e}")
            raise
        finally:
            if not committed:
                _log.warning("Transaction rolled back")
    
    async def _rollback_operation(self, op: dict):
        """Rollback a single operation."""
        op_type = op.get("type")
        if op_type == "store":
            await self.call_uri(
                "bos://D-Memory/delete",
                {"key": op["key"]}
            )
    
    # Pattern 5: Comprehensive error logging
    async def operation_with_logging(self, task_id: str):
        """Execute with comprehensive error context."""
        context = {
            "task_id": task_id,
            "organ": self.__class__.__name__,
            "timestamp": asyncio.get_event_loop().time()
        }
        
        try:
            _log.info(f"Starting operation", extra={"context": context})
            
            # Simulate work
            result = await self._do_work(task_id)
            
            _log.info(f"Operation completed", extra={
                "context": context,
                "result": result
            })
            return result
            
        except Exception as e:
            context["error"] = str(e)
            context["error_type"] = type(e).__name__
            
            _log.error(f"Operation failed", extra={"context": context}, exc_info=True)
            raise
    
    async def _do_work(self, task_id: str):
        """Simulate work."""
        await asyncio.sleep(0.1)
        return {"task_id": task_id, "status": "completed"}


async def demonstrate_patterns():
    """Demonstrate all error handling patterns."""
    print("\n🛡️ Error Handling Patterns\n")
    
    organ = ErrorHandlingOrgan()
    await organ.on_birth()
    
    # Pattern 1: Retry
    print("1️⃣  Retry with exponential backoff")
    try:
        result = await organ.retry_with_backoff(
            lambda: asyncio.sleep(0.1) or "success"
        )
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Failed after retries: {e}")
    
    # Pattern 2: Graceful degradation
    print("\n2️⃣  Graceful degradation")
    data = await organ.fetch_data_with_fallback("nonexistent_key")
    print(f"   Data: {data}")
    
    # Pattern 3: Circuit breaker
    print("\n3️⃣  Circuit breaker")
    for i in range(7):
        try:
            await organ.call_with_circuit_breaker(
                lambda: (_ for _ in ()).throw(Exception("Simulated failure"))
            )
        except Exception as e:
            print(f"   Attempt {i+1}: {e}")
    
    # Pattern 4: Transaction
    print("\n4️⃣  Transaction with rollback")
    async with organ.transaction() as ops:
        # Simulate operations
        ops.append({"type": "store", "key": "temp1"})
        ops.append({"type": "store", "key": "temp2"})
        print(f"   Operations: {ops}")
    
    # Pattern 5: Error logging
    print("\n5️⃣  Comprehensive error logging")
    try:
        await organ.operation_with_logging("task-123")
    except Exception as e:
        print(f"   Error caught: {e}")
    
    print("\n✅ Error handling patterns demonstrated!")


if __name__ == "__main__":
    exit_code = asyncio.run(demonstrate_patterns())
    sys.exit(0)
