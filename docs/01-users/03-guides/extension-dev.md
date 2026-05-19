---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Authority: docs/AGENTS.md
Summary: 'Extension Development Guide - Creating Unified Extensions for B-OS'
Tags: [extension, development, guide, tutorial]
---

# Extension Development Guide

## 0. 形式化摘要 ≝

```logic
Guide(ExtensionDevelopment) :
    Define(Goal)    : 指导开发者创建 B-OS 扩展
    Define(Scope)   : UnifiedExtension 接口、开发流程、最佳实践
    Define(Audience) : Extension Developers
```

---

## 1. 快速开始

### 1.1 创建第一个扩展

```bash
# 1. 创建扩展目录
mkdir -p config/extensions/my-first-extension

# 2. 创建 extension.yaml
cat > config/extensions/my-first-extension/extension.yaml << 'EOF'
name: my-first-extension
version: 1.0.0
description: "My first B-OS extension"
author: "Your Name"
capabilities:
  - example
eu_cost_per_call: 0.1
requires_network: false
EOF

# 3. 创建扩展代码
cat > config/extensions/my-first-extension/__init__.py << 'EOF'
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope
from organs.D_Execution.organs.extension_interface import UnifiedExtension


class MyFirstExtension(UnifiedExtension):
    extension_id = "my-first-extension"
    extension_version = "1.0.0"
    extension_tags = ["example"]
    extension_author = "Your Name"
    extension_description = "My first B-OS extension"

    def handle_task(self, envelope: MessageEnvelope) -> dict:
        payload = envelope.payload
        action = payload.get("action", "echo")
        
        if action == "echo":
            return {
                "status": "SUCCESS",
                "message": payload.get("message", "Hello from extension!")
            }
        
        return {
            "status": "FAILED",
            "error": f"Unknown action: {action}"
        }
EOF
```

### 1.2 加载和使用扩展

```python
from organs.D_Execution.organs.extension_loader import get_extension_loader

# 加载扩展
loader = get_extension_loader()
result = loader.load_from_path("config/extensions/my-first-extension")

if result.success:
    ext = result.extension
    
    # 激活
    ext.activate()
    
    # 使用
    from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope
    
    envelope = MessageEnvelope(
        source="user",
        target="my-first-extension",
        type="COMMAND",
        payload={"action": "echo", "message": "Hello World!"}
    )
    
    result = ext.handle_task(envelope)
    print(result)  # {"status": "SUCCESS", "message": "Hello World!"}
```

---

## 2. UnifiedExtension 接口详解

### 2.1 类属性

```python
class MyExtension(UnifiedExtension):
    # 必填
    extension_id = "unique-extension-id"      # 全局唯一标识
    extension_version = "1.0.0"               # SemVer 版本
    extension_tags = ["capability1", "cap2"]  # 能力标签
    
    # 可选
    extension_author = "Your Name"
    extension_description = "What this extension does"
```

### 2.2 核心方法

```python
class MyExtension(UnifiedExtension):
    
    def handle_task(self, envelope: MessageEnvelope) -> dict:
        """
        处理任务的主要方法。
        
        Args:
            envelope: 包含任务信息的信封
            
        Returns:
            dict 必须包含 "status": "SUCCESS" 或 "FAILED"
        """
        payload = envelope.payload
        
        # 你的业务逻辑
        result = do_something(payload)
        
        return {
            "status": "SUCCESS",           # 或 "FAILED"
            "result": result,               # 任意 JSON 可序列化数据
            "metadata": {                   # 可选元数据
                "processing_time_ms": 100
            }
        }
```

### 2.3 生命周期钩子

```python
class MyExtension(UnifiedExtension):
    
    def on_activate(self) -> None:
        """扩展被激活时调用"""
        # 初始化资源、建立连接等
        self._initialize_resources()
    
    def on_deactivate(self) -> None:
        """扩展被停用时调用"""
        # 清理资源、保存状态等
        self._cleanup()
    
    def on_install(self, context: InstallContext) -> None:
        """扩展安装时调用（一次性）"""
        # 创建配置文件、数据库表等
        pass
    
    def on_uninstall(self) -> None:
        """扩展卸载时调用"""
        # 清理持久化数据
        pass
```

### 2.4 跨域调用

```python
class MyExtension(UnifiedExtension):
    
    def handle_task(self, envelope: MessageEnvelope) -> dict:
        # 调用 D-Memory 存储数据
        memory_result = self.call_domain(
            "memory",           # 目标域
            "store",            # 动作
            {"key": "data", "value": envelope.payload}  # 参数
        )
        
        # 调用 D-Economy 查询余额
        balance = self.call_domain(
            "economy",
            "ledger/balance",
            {}
        )
        
        return {
            "status": "SUCCESS",
            "memory_result": memory_result,
            "balance": balance
        }
```

---

## 3. 高级功能

### 3.1 自定义配置

```python
class MyExtension(UnifiedExtension):
    
    def on_activate(self) -> None:
        # 访问配置
        api_key = self._config.get("api_key")
        timeout = self._config.get("timeout", 30)
        max_retries = self._config.get("max_retries", 3)
        
        self._client = SomeAPIClient(api_key, timeout)

# 激活时传入配置
ext.configure({
    "api_key": "secret123",
    "timeout": 60,
    "max_retries": 5
})
ext.activate()
```

### 3.2 EU 预算管理

```python
class MyExtension(UnifiedExtension):
    
    def accept(self, envelope: MessageEnvelope) -> Receipt:
        # 自定义 EU 验证逻辑
        eu_budget = envelope.eu_budget
        
        # 估算成本
        estimated_cost = self._estimate_cost(envelope)
        
        if eu_budget < estimated_cost:
            return Receipt(
                envelope_id=envelope.id,
                status="REJECTED",
                reason=f"EU budget too low. Need {estimated_cost}, got {eu_budget}"
            )
        
        return Receipt(
            envelope_id=envelope.id,
            status="ACCEPTED",
            estimated_eu=estimated_cost
        )
    
    def _estimate_cost(self, envelope: MessageEnvelope) -> float:
        # 基于任务复杂度估算 EU
        payload_size = len(str(envelope.payload))
        base_cost = 0.1
        size_multiplier = payload_size / 1000.0
        return base_cost + size_multiplier
```

### 3.3 健康检查

```python
class MyExtension(UnifiedExtension):
    
    def health_check(self) -> dict:
        # 基础健康检查
        base = super().health_check()
        
        # 扩展自定义健康指标
        if self.is_active:
            base.update({
                "api_connection": self._check_api_connection(),
                "queue_depth": len(self._task_queue),
                "cache_hit_rate": self._cache.stats()["hit_rate"]
            })
        
        return base
```

### 3.4 异步执行

```python
import asyncio

class MyExtension(UnifiedExtension):
    
    async def _handle_task_async(self, envelope: MessageEnvelope) -> dict:
        """
        自定义异步实现。
        默认实现会在线程池中运行同步的 handle_task。
        """
        # 异步 I/O 操作
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.example.com") as resp:
                data = await resp.json()
        
        return {
            "status": "SUCCESS",
            "data": data
        }
```

---

## 4. 开发工具

### 4.1 使用 ExtensionLoader 测试

```python
from organs.D_Execution.organs.extension_loader import get_extension_loader

loader = get_extension_loader()

# 开发时热重载
result = loader.load_from_path("./my-extension")
if result.success:
    ext = result.extension
    
    # 测试
    test_envelope = MessageEnvelope(
        source="test",
        target=ext.extension_id,
        type="COMMAND",
        payload={"action": "test"}
    )
    
    result = ext.handle_task(test_envelope)
    print(f"Test result: {result}")
    
    # 修改代码后重新加载
    loader.unload(ext.extension_id)
    result = loader.load_from_path("./my-extension")
```

### 4.2 调试技巧

```python
# 启用详细日志
import logging
logging.getLogger("organs.D_Execution.organs.extension").setLevel(logging.DEBUG)

# 检查扩展状态
print(f"Extension ID: {ext.extension_id}")
print(f"State: {ext.state}")
print(f"Is Active: {ext.is_active}")
print(f"Health: {ext.health_check()}")

# 查看清单
manifest = ext.get_manifest()
print(f"Capabilities: {manifest.capabilities}")
print(f"Endpoint: {manifest.endpoint}")
```

---

## 5. 从 Plugin 迁移

### 5.1 使用迁移助手

```python
from organs.D_Execution.organs.plugin_worker_bridge import MigrationHelper

# 分析现有插件
class MyOldPlugin(BosPlugin):
    plugin_id = "old-plugin"
    plugin_version = "1.0.0"
    plugin_tags = ["test"]

report = MigrationHelper.analyze_plugin(MyOldPlugin)
print(f"Auto-migratable: {report['auto_migratable']}")
print(f"Recommendations: {report['recommendations']}")

# 生成迁移代码
migrated_code = MigrationHelper.generate_migrated_code(MyOldPlugin)
print(migrated_code)
```

### 5.2 手动迁移检查清单

| 步骤 | BosPlugin | UnifiedExtension | 说明 |
|------|-----------|------------------|------|
| 1 | `BosPlugin` | `UnifiedExtension` | 更改基类 |
| 2 | `plugin_id` | `extension_id` | 重命名属性 |
| 3 | `plugin_version` | `extension_version` | 重命名属性 |
| 4 | `plugin_tags` | `extension_tags` | 重命名属性 |
| 5 | `execute()` | `handle_task()` | 重命名方法 |
| 6 | 直接返回 | `{"status": "SUCCESS", "result": ...}` | 更改返回格式 |

### 5.3 使用桥接器（临时方案）

```python
from organs.D_Execution.organs.plugin_worker_bridge import PluginWorkerAdapter

# 包装现有插件
old_plugin = MyOldPlugin()
adapter = PluginWorkerAdapter(old_plugin)

# 现在可以作为 UnifiedExtension 使用
adapter.activate()
adapter.handle_task(envelope)
```

---

## 6. 最佳实践

### 6.1 设计原则

1. **单一职责**：每个扩展只做一件事
2. **能力声明**：准确声明 `extension_tags`，便于发现
3. **优雅降级**：处理依赖不可用时的情况
4. **资源管理**：在 `on_deactivate` 中清理资源

### 6.2 安全准则

```python
class SecureExtension(UnifiedExtension):
    
    def handle_task(self, envelope: MessageEnvelope) -> dict:
        # 1. 验证输入
        payload = envelope.payload
        if not self._validate_input(payload):
            return {"status": "FAILED", "error": "Invalid input"}
        
        # 2. 最小权限原则
        # 不要存储敏感数据
        # 使用 BOS-URI 调用其他域，而非直接导入
        
        # 3. 错误处理
        try:
            result = self._process(payload)
        except Exception as e:
            # 不要暴露内部细节
            _log.exception("Processing failed")
            return {"status": "FAILED", "error": "Internal error"}
        
        return {"status": "SUCCESS", "result": result}
```

### 6.3 性能优化

```python
class OptimizedExtension(UnifiedExtension):
    
    def on_activate(self) -> None:
        # 预加载模型/资源
        self._model = load_model()  # 一次性加载
        self._cache = {}  # 结果缓存
    
    def handle_task(self, envelope: MessageEnvelope) -> dict:
        payload = envelope.payload
        
        # 缓存检查
        cache_key = hash(str(payload))
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        # 处理
        result = self._model.predict(payload)
        
        # 缓存结果（有大小限制）
        if len(self._cache) < 100:
            self._cache[cache_key] = result
        
        return result
```

### 6.4 生态生产就绪策略（readiness / compatibility / rollback / fail-close）

SharedBrain 对 Extension 与 MCP 生态采用统一发布就绪策略，机读真值为：
`docs/04-releases/_truth/ecosystem-readiness-policy.json`。

| Readiness 级别 | 适用场景 | 兼容性预期 | 发布要求 |
|---|---|---|---|
| `r0-experimental` | 探索验证 | 不提供跨版本兼容承诺 | 明确标注实验性质，禁止作为默认生产路径 |
| `r1-pilot` | 受控试点 | 在试点窗口内尽力保持兼容 | 需要 owner 评审、已验证回滚、保留 core fallback |
| `r2-production-candidate` | 广泛预生产 | 默认保持向后兼容；若破坏需迁移说明 | 需要兼容性证据、runbook 覆盖、回滚演练 |
| `r3-production` | 生产关键路径 | 稳定兼容契约，破坏性变更需审批 | 需要运维 owner、告警与持续治理检查 |

**默认 fail-close 策略：`conditional`（条件性 fail-close）**

- 生产关键工作流：以下任一条件满足即 fail-close，必须阻断并回退到已知 core 路径：
  - readiness 低于 `r3-production`
  - 兼容性检查缺失或失败
  - 回滚路径未定义或未验证
  - 必需的安全/合规评审缺失
  - 运行时出现持续性关键降级
- 非关键工作流：允许降级运行，但必须满足：
  - 明确风险标签（risk labeling）
  - 明确 fallback 路径
  - owner 明确确认

**回滚路径最小要求**

1. 可切回的已知可用版本（或可关闭开关）
2. 文档化 fallback 命令/流程
3. owner/on-call 确认
4. 回滚后验证步骤

---

## 7. 故障排除

### 7.1 常见问题

**问题：扩展无法加载**
```python
# 检查清单：
# 1. extension.yaml 存在且格式正确
# 2. __init__.py 存在
# 3. 包含 UnifiedExtension 子类
# 4. extension_id 全局唯一
```

**问题：跨域调用失败**
```python
# 确保：
# 1. 使用正确的 domain 名称
# 2. action 存在且可访问
# 3. payload 格式正确
result = self.call_domain("memory", "store", {"key": "test", "value": "data"})
```

**问题：EU 预算不足**
```python
# 在 accept() 中调整估算
# 或在配置中增加预算
ext.configure({"max_eu_budget": 200.0})
```

### 7.2 调试模式

```bash
# 启用扩展调试日志
export BOS_LOG_LEVEL=DEBUG
export BOS_EXTENSION_DEBUG=1

# 运行测试
python3 -c "
from organs.D_Execution.organs.extension_loader import get_extension_loader
loader = get_extension_loader()
result = loader.load_from_path('config/extensions/my-extension')
print(result)
"
```

---

## 8. 示例库

### 8.1 文件处理扩展

```python
class FileProcessorExtension(UnifiedExtension):
    extension_id = "file-processor"
    extension_tags = ["file", "text", "csv", "json"]
    
    def handle_task(self, envelope):
        payload = envelope.payload
        file_path = payload.get("file_path")
        operation = payload.get("operation")
        
        if operation == "read_csv":
            import pandas as pd
            df = pd.read_csv(file_path)
            return {
                "status": "SUCCESS",
                "columns": list(df.columns),
                "row_count": len(df),
                "preview": df.head().to_dict()
            }
        
        # ... 其他操作
```

### 8.2 API 客户端扩展

```python
class APIClientExtension(UnifiedExtension):
    extension_id = "api-client"
    extension_tags = ["http", "api", "web"]
    
    def on_activate(self):
        import requests
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {self._config.get('api_key')}"
        })
    
    def handle_task(self, envelope):
        payload = envelope.payload
        method = payload.get("method", "GET")
        url = payload.get("url")
        
        response = self._session.request(method, url)
        
        return {
            "status": "SUCCESS" if response.ok else "FAILED",
            "status_code": response.status_code,
            "data": response.json() if response.content else None
        }
```

---

## 9. 参考资源

- [Extension Framework Architecture](../../20-architecture/README.md)
- [BOS-URI Protocol](../../20-architecture/30-bos-uri-contract-protocol.md)

---

**文档版本**: 1.0.0  
**最后更新**: 2026-03-25  
**状态**: ✅ Active
