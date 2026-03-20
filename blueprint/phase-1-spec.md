# Phase 1: 繁殖能力建设 - 详细技术规范

**项目代号**: Project REPRO (Reproduction)
**周期**: 4-6周
**优先级**: P0 (关键路径)
**负责人**: Team Alpha
**目标跃迁**: 繁殖能力 3/10 → 7/10

---

## 📋 需求分析

### 功能需求

#### FR-1: 自动节点孵化
**描述**: 系统能够从配置模板自动创建新实例
**优先级**: P0
**验收标准**:
- [ ] 支持3种配置模板: minimal, standard, production
- [ ] 单个实例孵化时间 <5分钟
- [ ] 支持100%自动化部署（无人工干预）

#### FR-2: 配置继承机制
**描述**: 子节点能够继承父节点的配置和知识
**优先级**: P0
**验收标准**:
- [ ] 子节点继承父节点80%配置项
- [ ] 支持配置覆盖和扩展
- [ ] 继承过程可追溯和审计

#### FR-3: 脐带连接协议
**描述**: 父子节点间建立管理和监控通道
**优先级**: P0
**验收标准**:
- [ ] 支持heartbeat健康检查
- [ ] 支持远程日志收集
- [ ] 支持配置同步推送
- [ ] 连接断开自动重连

#### FR-4: 多节点编排
**描述**: 支持同时创建和管理多个子节点
**优先级**: P1
**验收标准**:
- [ ] 支持并行创建10+节点
- [ ] 节点间资源隔离
- [ ] 统一监控视图

### 非功能需求

#### NFR-1: 性能
- 孵化延迟: <300秒 (5分钟)
- 配置继承: <10秒
- 脐带heartbeat: 1秒间隔

#### NFR-2: 可靠性
- 孵化成功率: >95%
- 脐带连接可用性: >99%
- 故障恢复时间: <60秒

#### NFR-3: 可扩展性
- 支持新配置模板热插拔
- 支持自定义继承策略
- 支持插件式脐带协议

#### NFR-4: 安全性
- 配置加密存储
- 脐带通信加密
- 访问控制和审计

---

## 🏗️ 架构设计

### 系统架构图

```
┌─────────────────────────────────────────────────────────┐
│                    CLI Layer                           │
│  bos clone --spawn <template> --from <parent-id>       │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│              OrganIncubator (孵化器)                     │
│  ┌──────────────────────────────────────────────────┐   │
│  │ 1. Template Resolution                            │   │
│  │    - Load config template                         │   │
│  │    - Apply inheritance rules                      │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │ 2. Instance Deployment                            │   │
│  │    - Docker container provisioning                │   │
│  │    - Network configuration                        │   │
│  │    - Storage provisioning                         │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │ 3. Initialization                                │   │
│  │    - Run bootstrap sequence                       │   │
│  │    - Execute health checks                        │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │ 4. Umbilical Connection                          │   │
│  │    - Establish management channel                 │   │
│  │    - Start heartbeat exchange                     │   │
│  │    - Register with parent                         │   │
│  └──────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
┌───────▼──────┐ ┌──▼────┐ ┌─────▼─────────┐
│ Docker API   │ │Config │ │ Umbilical     │
│              │ │Store  │ │ Protocol      │
└──────────────┘ └───────┘ └───────────────┘
```

### 核心组件设计

#### 1. OrganIncubator (孵化器)

**职责**: 统筹节点孵化全流程

**核心接口**:
```python
class OrganIncubator:
    """器官孵化器 - 负责从模板创建新BOS实例"""

    async def spawn_instance(
        self,
        template_name: str,
        instance_id: str,
        parent_id: Optional[str] = None,
        config_overrides: Optional[Dict] = None
    ) -> SpawnResult:
        """
        孵化新实例

        Args:
            template_name: 配置模板名称 (minimal|standard|production)
            instance_id: 新实例ID
            parent_id: 父节点ID（用于继承配置）
            config_overrides: 配置覆盖项

        Returns:
            SpawnResult: 包含实例信息、连接凭证、状态
        """

    async def list_instances(self) -> List[InstanceInfo]:
        """列出所有已孵化的实例"""

    async def terminate_instance(self, instance_id: str) -> bool:
        """终止指定实例"""
```

**状态机**:
```
IDLE → PREPARING → DEPLOYING → INITIALIZING → CONNECTING → ACTIVE
                                ↓              ↓
                            FAILED          DISCONNECTED
```

#### 2. TemplateManager (模板管理器)

**职责**: 管理配置模板和继承规则

**核心接口**:
```python
class TemplateManager:
    """配置模板管理器"""

    async def load_template(self, name: str) -> ConfigTemplate:
        """加载配置模板"""

    async def apply_inheritance(
        self,
        template: ConfigTemplate,
        parent_config: Optional[Dict]
    ) -> Dict:
        """应用配置继承规则"""

    async def validate_config(self, config: Dict) -> ValidationResult:
        """验证配置完整性"""
```

**配置模板schema**:
```yaml
# config/templates/minimal.yaml
name: minimal
description: 最小化部署模板
resources:
  cpu: "0.5"
  memory: "1Gi"
  storage: "10Gi"
organs:
  - D-Execution
  - D-Memory
  - D-Economy
features:
  swarm: false
  federation: false
  monitoring: basic
```

#### 3. UmbilicalProtocol (脐带协议)

**职责**: 父子节点通信和管理

**核心接口**:
```python
class UmbilicalProtocol:
    """脐带协议 - 父子节点通信"""

    async def establish_connection(
        self,
        child_id: str,
        parent_id: str
    ) -> UmbilicalConnection:
        """建立脐带连接"""

    async def send_heartbeat(self) -> HeartbeatStatus:
        """发送心跳"""

    async def sync_config(self, config_delta: Dict) -> bool:
        """同步配置"""

    async def collect_logs(self, filter: LogFilter) -> List[LogEntry]:
        """收集日志"""
```

**协议消息格式**:
```json
{
  "version": "1.0",
  "type": "heartbeat|config|log|control",
  "timestamp": "2026-03-20T15:00:00Z",
  "source_id": "child-instance-1",
  "target_id": "parent-instance",
  "payload": {
    "status": "healthy",
    "metrics": {...},
    "alerts": [...]
  }
}
```

#### 4. DeploymentEngine (部署引擎)

**职责**: 容器编排和部署

**核心接口**:
```python
class DeploymentEngine:
    """部署引擎 - 处理容器化部署"""

    async def provision_container(
        self,
        config: InstanceConfig
    ) -> ContainerID:
        """创建容器"""

    async def configure_network(
        self,
        container_id: str,
        network_config: NetworkConfig
    ) -> bool:
        """配置网络"""

    async def provision_storage(
        self,
        container_id: str,
        storage_spec: StorageSpec
    ) -> StoragePath:
        """分配存储"""

    async def start_container(
        self,
        container_id: str
    ) -> bool:
        """启动容器"""
```

---

## 📁 文件结构

```
organs/D-Genesis/organs/
├── incubator.py                 # 主孵化器
├── template_manager.py          # 模板管理
├── umbilical_protocol.py        # 脐带协议
├── deployment_engine.py         # 部署引擎
└── bootstrap/
    └── instance_bootstrap.py   # 实例启动脚本

config/
└── templates/                   # 配置模板
    ├── minimal.yaml
    ├── standard.yaml
    └── production.yaml

deployment/
├── docker/
│   ├── Dockerfile.prod
│   └── docker-compose.spawn.yml
└── scripts/
    ├── spawn.sh
    └── bootstrap.sh

bin/
└── cli-commands/
    └── spawn.py                # CLI命令实现

tests/integration/
└── test_incubation.py           # 集成测试
```

---

## 🔧 技术实现细节

### 1. 配置继承算法

```python
def apply_inheritance(
    base_template: Dict,
    parent_config: Optional[Dict],
    overrides: Optional[Dict]
) -> Dict:
    """
    配置继承算法

    继承规则:
    1. 基础模板 (base_template) - 默认值
    2. 父节点配置 (parent_config) - 覆盖基础
    3. 显式覆盖 (overrides) - 最高优先级

    特殊处理:
    - secrets: 不继承，必须显式指定
    - instance_id: 强制唯一，不允许继承
    - network: 合并配置而非覆盖
    """

    config = deepcopy(base_template)

    # 应用父节点配置
    if parent_config:
        for key, value in parent_config.items():
            if key in INHERITABLE_KEYS:
                if key in MERGE_KEYS:
                    config[key] = deep_merge(config.get(key, {}), value)
                else:
                    config[key] = value

    # 应用显式覆盖
    if overrides:
        for key, value in overrides.items():
            config[key] = value

    # 验证最终配置
    return validate_config(config)
```

### 2. Docker镜像构建

```dockerfile
# deployment/docker/Dockerfile.prod
FROM python:3.11-slim

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制项目文件
WORKDIR /app
COPY . .

# 安装Python依赖
RUN pip install --no-cache-dir -e .

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s \
    CMD python -m nucleus.Z-Microkernel.infrastructure.bos_daemon health || exit 1

# 暴露端口
EXPOSE 7420 7421

# 启动命令
CMD ["python", "-m", "nucleus.Z-Microkernel.infrastructure.bos_daemon", "daemon", "start"]
```

### 3. 脐带连接心跳

```python
async def heartbeat_loop(
    umbilical: UmbilicalConnection,
    interval: int = 1
):
    """心跳循环"""
    while umbilical.is_active:
        try:
            status = await collect_system_status()
            await umbilical.send_heartbeat(status)
            await asyncio.sleep(interval)
        except ConnectionError:
            logger.warning(f"心跳丢失，尝试重连...")
            if await umbilical.reconnect():
                logger.info("重连成功")
            else:
                logger.error("重连失败，标记断开")
                break
```

---

## 🧪 测试策略

### 单元测试

```python
class TestOrganIncubator(unittest.TestCase):
    """孵化器单元测试"""

    def test_spawn_with_minimal_template(self):
        """测试最小模板孵化"""
        incubator = OrganIncubator()
        result = incubator.spawn_instance(
            template_name="minimal",
            instance_id="test-1"
        )
        self.assertTrue(result.success)
        self.assertEqual(result.status, "active")

    def test_config_inheritance(self):
        """测试配置继承"""
        parent_config = {"organs": ["D-Execution", "D-Memory"]}
        result = incubator.spawn_instance(
            template_name="standard",
            parent_id="parent-1"
        )
        self.assertIn("D-Execution", result.config["organs"])

    def test_umbilical_connection(self):
        """测试脐带连接"""
        connection = await umbilical.establish_connection(
            child_id="child-1",
            parent_id="parent-1"
        )
        self.assertTrue(connection.is_active)
```

### 集成测试

```python
class TestIncubationIntegration(unittest.TestCase):
    """孵化集成测试"""

    async def test_full_lifecycle(self):
        """完整生命周期测试"""
        # 1. 孵化
        result = await incubator.spawn_instance(
            template_name="production",
            instance_id="integration-test-1"
        )
        self.assertTrue(result.success)

        # 2. 初始化
        status = await incubator.wait_for_ready(
            instance_id="integration-test-1",
            timeout=300
        )
        self.assertEqual(status, "active")

        # 3. 脐带连接
        connection = await umbilical.establish_connection(
            child_id="integration-test-1",
            parent_id="parent"
        )
        self.assertTrue(connection.is_active)

        # 4. 心跳验证
        heartbeat = await connection.receive_heartbeat()
        self.assertEqual(heartbeat["status"], "healthy")

        # 5. 清理
        await incubator.terminate_instance("integration-test-1")
```

### 性能测试

```python
class TestIncubationPerformance(unittest.TestCase):
    """性能测试"""

    def test_spawn_time_baseline(self):
        """孵化时间基线测试"""
        start = time.time()
        result = incubator.spawn_instance(
            template_name="minimal",
            instance_id="perf-test-1"
        )
        duration = time.time() - start

        self.assertLess(duration, 300)  # <5分钟
        print(f"孵化耗时: {duration}秒")

    def test_concurrent_spawn(self):
        """并发孵化测试"""
        async def spawn_multiple(count=10):
            tasks = [
                incubator.spawn_instance(
                    template_name="minimal",
                    instance_id=f"concurrent-{i}"
                )
                for i in range(count)
            ]
            results = await asyncio.gather(*tasks)
            return results

        results = await spawn_multiple(10)
        success_count = sum(1 for r in results if r.success)
        self.assertGreaterEqual(success_count, 9)  # >90%成功率
```

---

## 📊 监控指标

### 关键指标

| 指标 | 类型 | 目标值 | 告警阈值 |
|------|------|--------|----------|
| 孵化成功率 | Gauge | >95% | <90% |
| 孵化时间 | Histogram | <300s | >400s |
| 脐带连接可用性 | Gauge | >99% | <95% |
| 心跳延迟 | Histogram | <1s | >5s |
| 活跃实例数 | Counter | - | - |

### Prometheus指标定义

```python
from prometheus_client import Counter, Histogram, Gauge

# 孵化指标
incubation_attempts = Counter(
    'incubation_attempts_total',
    'Total incubation attempts',
    ['template', 'status']
)

incubation_duration = Histogram(
    'incubation_duration_seconds',
    'Incubation duration',
    ['template'],
    buckets=[60, 120, 180, 240, 300, 600]
)

active_instances = Gauge(
    'active_instances',
    'Number of active instances',
    ['template']
)

# 脐带指标
umbilical_connections = Gauge(
    'umbilical_connections',
    'Active umbilical connections',
    ['status']
)

heartbeat_latency = Histogram(
    'heartbeat_latency_seconds',
    'Heartbeat round-trip time',
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0]
)
```

---

## 🔐 安全考虑

### 1. 配置安全

```python
# 敏感配置加密
def encrypt_sensitive_config(config: Dict) -> Dict:
    """加密敏感配置"""
    sensitive_keys = [
        'api_keys',
        'database_password',
        'encryption_keys'
    ]

    for key in sensitive_keys:
        if key in config:
            config[key] = encrypt(
                config[key],
                key=get_instance_key()
            )

    return config
```

### 2. 脐带通信加密

```python
# mTLS加密脐带连接
async def create_secure_umbilical(
    child_id: str,
    parent_id: str
) -> UmbilicalConnection:
    """创建加密脐带连接"""

    # 1. 加载证书
    cert = load_certificate(child_id)

    # 2. 建立TLS连接
    ssl_context = ssl.create_default_context()
    ssl_context.load_cert_chain(cert['cert'], cert['key'])
    ssl_context.load_verify_locations(cafile=cert['ca'])

    # 3. 创建连接
    connection = await UmbilicalConnection.connect(
        parent_id=parent_id,
        ssl_context=ssl_context
    )

    return connection
```

---

## 📝 API文档

### CLI接口

```bash
# 孵化新实例
$ bos clone --spawn minimal --id test-instance-1

# 从父节点继承
$ bos clone --spawn standard --from parent-instance-1

# 配置覆盖
$ bos clone --spawn production --config-overrides='{"organs":["D-Execution"]}'

# 列出实例
$ bos instance list

# 查看实例状态
$ bos instance status test-instance-1

# 终止实例
$ bos instance terminate test-instance-1
```

### Python API

```python
from organs.D-Genesis.organs.incubator import OrganIncubator

# 创建孵化器
incubator = OrganIncubator()

# 孵化实例
result = await incubator.spawn_instance(
    template_name="minimal",
    instance_id="my-instance",
    parent_id="parent-instance"
)

# 检查状态
status = await incubator.get_instance_status("my-instance")
print(f"状态: {status['state']}")
print(f"健康: {status['health']}")
```

---

## ✅ 验收标准

### 功能验收

- [ ] 支持minimal/standard/production三种模板
- [ ] 单个实例孵化时间<5分钟
- [ ] 配置继承正确率>95%
- [ ] 脐带连接成功率>99%
- [ ] 支持10+并发实例

### 质量验收

- [ ] 单元测试覆盖率>85%
- [ ] 集成测试通过率100%
- [ ] 性能测试达标
- [ ] 安全扫描无高危漏洞
- [ ] 代码review通过

### 文档验收

- [ ] API文档完整
- [ ] 用户手册清晰
- [ ] 运维文档齐全
- [ ] 架构评审通过

---

*文档版本: v1.0*
*创建日期: 2026-03-20*
*负责人: Team Alpha*
*审核状态: 待ARB Review*
