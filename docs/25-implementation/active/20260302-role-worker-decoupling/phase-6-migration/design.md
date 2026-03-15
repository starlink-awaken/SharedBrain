---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: 迁移与优化 phase 设计文档 for the role-worker decoupling project.
Tags:
- implementation
- roles
- workers
- migration
- design
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerPhase6MigrationDesign) :
    Define(Goal)    : 描述 迁移与优化 阶段的实现方案
    Define(Scope)   : 迁移与优化 phase 的设计边界与依赖
□ (Phase_Artifact_Clear ↔ Readers_can_follow_the_design_boundary_and_phase_dependencies)
Constraint: "[!!] Phase design docs must stay solution-oriented and preserve phase boundaries"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务进入 迁移与优化 阶段的 设计方案 时，参考本页。
>
> **使用时机**:
> 1. 查看 迁移与优化 phase 的当前 设计方案时
> 2. 评审 phase 设计边界时
>
> **禁止行为**:
> - 不要把 design 文档写成泛化愿景说明

# Phase 6: 迁移与优化 - 设计文档

## 1. 迁移策略

### 1.1 迁移方案对比

| 方案 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| 停机迁移 | 简单、可靠 | 服务中断 | 小规模系统 |
| 双写迁移 | 无缝切换 | 复杂、资源消耗大 | 大规模系统 |
| 增量迁移 | 风险可控 | 周期长 | 中等规模系统 |
| 影子模式 | 验证充分 | 资源消耗大 | 关键系统 |

**选择**：增量迁移 + 双写验证

### 1.2 迁移流程

```
阶段 1: 准备阶段 (Day 1-2)
├── 数据备份
├── 迁移工具开发
├── 测试环境验证
└── 制定回滚方案

阶段 2: 双写阶段 (Day 3-5)
├── 启动双写模式
├── 新旧系统同时写入
├── 数据一致性验证
└── 性能监控

阶段 3: 数据迁移 (Day 6-8)
├── 历史数据迁移
├── 增量数据同步
├── 数据完整性验证
└── 数据一致性验证

阶段 4: 切换阶段 (Day 9-10)
├── 灰度切换读流量
├── 监控系统指标
├── 逐步增加流量
└── 全量切换

阶段 5: 清理阶段 (Day 11-12)
├── 停止双写
├── 清理旧数据
├── 归档备份
└── 文档更新
```

## 2. 数据迁移设计

### 2.1 数据迁移工具

```python
from typing import Iterator, Dict, List
import sqlite3
import json
from datetime import datetime

class DataExporter:
    """数据导出器"""

    def __init__(self, source_db: str):
        self.source_db = source_db

    def export_roles(self, batch_size: int = 100) -> Iterator[List[Dict]]:
        """导出角色数据（批量）"""
        conn = sqlite3.connect(self.source_db)
        cursor = conn.cursor()

        offset = 0
        while True:
            cursor.execute(
                "SELECT * FROM roles LIMIT ? OFFSET ?",
                (batch_size, offset)
            )
            rows = cursor.fetchall()

            if not rows:
                break

            # 转换为字典
            batch = []
            for row in rows:
                batch.append(self._row_to_dict(row))

            yield batch
            offset += batch_size

        conn.close()

    def export_to_file(self, output_file: str):
        """导出到文件"""
        with open(output_file, 'w') as f:
            for batch in self.export_roles():
                for item in batch:
                    f.write(json.dumps(item) + '\n')

    def _row_to_dict(self, row) -> Dict:
        """行转字典"""
        # 实现转换逻辑
        pass

class DataTransformer:
    """数据转换器"""

    def __init__(self):
        self.transformation_rules = {}

    def transform_role(self, old_role: Dict) -> Dict:
        """转换角色数据"""
        # 旧格式 -> 新格式
        new_role = {
            'role_id': old_role.get('id'),
            'name': old_role.get('name'),
            'type': self._map_role_type(old_role.get('type')),
            'version': '1.0.0',
            'created_at': old_role.get('created_at'),
            'updated_at': datetime.now().timestamp(),
            'personality': self._extract_personality(old_role),
            'permissions': self._extract_permissions(old_role),
            'state': self._extract_state(old_role),
            'metadata': old_role.get('metadata', {})
        }

        return new_role

    def _map_role_type(self, old_type: str) -> str:
        """映射角色类型"""
        type_mapping = {
            'arch': 'architect',
            'dev': 'developer',
            'test': 'tester',
            # ...
        }
        return type_mapping.get(old_type, 'custom')

    def _extract_personality(self, old_role: Dict) -> Dict:
        """提取人格特征"""
        return {
            'traits': old_role.get('traits', []),
            'communication_style': old_role.get('style', 'professional'),
            'decision_making': 'data_driven',
            'expertise_areas': old_role.get('skills', []),
            'work_style': 'collaborative'
        }

    def _extract_permissions(self, old_role: Dict) -> Dict:
        """提取权限"""
        return {
            'access_level': old_role.get('level', 5),
            'allowed_operations': old_role.get('permissions', ['read']),
            'resource_quota': {
                'eu_daily': old_role.get('quota', 1000)
            },
            'domain_access': ['all']
        }

    def _extract_state(self, old_role: Dict) -> Dict:
        """提取状态"""
        return {
            'current_task': None,
            'active_worker': None,
            'last_active': old_role.get('last_active', datetime.now().timestamp()),
            'session_count': 0,
            'status': 'idle'
        }

class DataImporter:
    """数据导入器"""

    def __init__(self, target_db: str):
        self.target_db = target_db

    def import_roles(self, roles: List[Dict]) -> int:
        """导入角色数据"""
        conn = sqlite3.connect(self.target_db)
        cursor = conn.cursor()

        imported_count = 0
        for role in roles:
            try:
                cursor.execute("""
                    INSERT INTO role_profiles (
                        role_id, name, type, version, created_at, updated_at,
                        personality, permissions, state, metadata, status, last_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    role['role_id'],
                    role['name'],
                    role['type'],
                    role['version'],
                    role['created_at'],
                    role['updated_at'],
                    json.dumps(role['personality']),
                    json.dumps(role['permissions']),
                    json.dumps(role['state']),
                    json.dumps(role['metadata']),
                    'active',
                    role['state']['last_active']
                ))
                imported_count += 1
            except Exception as e:
                print(f"Failed to import role {role['role_id']}: {e}")

        conn.commit()
        conn.close()

        return imported_count

    def import_from_file(self, input_file: str) -> int:
        """从文件导入"""
        roles = []
        with open(input_file, 'r') as f:
            for line in f:
                roles.append(json.loads(line))

        return self.import_roles(roles)

class DataValidator:
    """数据验证器"""

    def __init__(self, source_db: str, target_db: str):
        self.source_db = source_db
        self.target_db = target_db

    def validate_count(self) -> bool:
        """验证数据量"""
        source_count = self._count_records(self.source_db, 'roles')
        target_count = self._count_records(self.target_db, 'role_profiles')

        return source_count == target_count

    def validate_integrity(self) -> List[str]:
        """验证数据完整性"""
        errors = []

        # 检查必填字段
        conn = sqlite3.connect(self.target_db)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT role_id FROM role_profiles
            WHERE name IS NULL OR type IS NULL
        """)

        invalid_roles = cursor.fetchall()
        if invalid_roles:
            errors.append(f"Found {len(invalid_roles)} roles with missing required fields")

        conn.close()

        return errors

    def validate_consistency(self) -> List[str]:
        """验证数据一致性"""
        errors = []

        # 对比源数据和目标数据
        source_conn = sqlite3.connect(self.source_db)
        target_conn = sqlite3.connect(self.target_db)

        source_cursor = source_conn.cursor()
        target_cursor = target_conn.cursor()

        # 抽样检查
        source_cursor.execute("SELECT id, name FROM roles LIMIT 100")
        source_samples = source_cursor.fetchall()

        for role_id, name in source_samples:
            target_cursor.execute(
                "SELECT name FROM role_profiles WHERE role_id = ?",
                (role_id,)
            )
            target_row = target_cursor.fetchone()

            if not target_row:
                errors.append(f"Role {role_id} not found in target")
            elif target_row[0] != name:
                errors.append(f"Role {role_id} name mismatch")

        source_conn.close()
        target_conn.close()

        return errors

    def _count_records(self, db_path: str, table: str) -> int:
        """统计记录数"""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        conn.close()
        return count
```

### 2.2 双写模式

```python
class DualWriteManager:
    """双写管理器"""

    def __init__(self, old_storage, new_storage):
        self.old_storage = old_storage
        self.new_storage = new_storage
        self.dual_write_enabled = False
        self.write_errors = []

    def enable_dual_write(self):
        """启用双写"""
        self.dual_write_enabled = True

    def disable_dual_write(self):
        """禁用双写"""
        self.dual_write_enabled = False

    def write(self, data: Dict) -> bool:
        """双写数据"""
        if not self.dual_write_enabled:
            # 只写新系统
            return self.new_storage.write(data)

        # 双写模式
        old_success = False
        new_success = False

        try:
            old_success = self.old_storage.write(data)
        except Exception as e:
            self.write_errors.append(('old', str(e)))

        try:
            new_success = self.new_storage.write(data)
        except Exception as e:
            self.write_errors.append(('new', str(e)))

        # 至少一个成功即可
        return old_success or new_success

    def verify_consistency(self) -> List[str]:
        """验证一致性"""
        errors = []

        # 对比新旧系统数据
        old_data = self.old_storage.read_all()
        new_data = self.new_storage.read_all()

        for key in old_data:
            if key not in new_data:
                errors.append(f"Key {key} missing in new system")
            elif old_data[key] != new_data[key]:
                errors.append(f"Key {key} data mismatch")

        return errors
```

## 3. 性能优化设计

### 3.1 数据库优化

```sql
-- 优化索引策略
-- 1. 复合索引（常用查询组合）
CREATE INDEX idx_role_type_status ON role_profiles(type, status);
CREATE INDEX idx_role_last_active_status ON role_profiles(last_active, status);

-- 2. 覆盖索引（避免回表）
CREATE INDEX idx_role_list ON role_profiles(role_id, name, type, status);

-- 3. 部分索引（减少索引大小）
CREATE INDEX idx_active_roles ON role_profiles(role_id) WHERE status = 'active';

-- 4. 表达式索引
CREATE INDEX idx_role_name_lower ON role_profiles(LOWER(name));

-- 优化查询
-- 使用 EXPLAIN QUERY PLAN 分析查询
EXPLAIN QUERY PLAN
SELECT * FROM role_profiles WHERE type = 'architect' AND status = 'active';

-- 查询缓存（应用层实现）
-- 见 QueryCache 类
```

```python
class QueryCache:
    """查询缓存"""

    def __init__(self, max_size: int = 1000, ttl: int = 300):
        self.max_size = max_size
        self.ttl = ttl  # 秒
        self._cache: Dict[str, tuple] = {}  # key -> (data, timestamp)

    def get(self, query: str, params: tuple) -> Optional[Any]:
        """获取缓存"""
        cache_key = self._make_key(query, params)

        if cache_key in self._cache:
            data, timestamp = self._cache[cache_key]

            # 检查过期
            if (datetime.now().timestamp() - timestamp) < self.ttl:
                return data
            else:
                del self._cache[cache_key]

        return None

    def put(self, query: str, params: tuple, data: Any):
        """放入缓存"""
        cache_key = self._make_key(query, params)

        # LRU 淘汰
        if len(self._cache) >= self.max_size:
            oldest_key = min(self._cache.items(), key=lambda x: x[1][1])[0]
            del self._cache[oldest_key]

        self._cache[cache_key] = (data, datetime.now().timestamp())

    def invalidate(self, pattern: str):
        """使缓存失效"""
        keys_to_delete = [k for k in self._cache.keys() if pattern in k]
        for key in keys_to_delete:
            del self._cache[key]

    def _make_key(self, query: str, params: tuple) -> str:
        """生成缓存键"""
        import hashlib
        key_str = f"{query}:{params}"
        return hashlib.md5(key_str.encode()).hexdigest()
```

### 3.2 代码优化

```python
# 优化前：多次数据库查询
def get_role_with_details(role_id: str):
    role = db.query("SELECT * FROM role_profiles WHERE role_id = ?", (role_id,))
    permissions = db.query("SELECT * FROM role_permissions WHERE role_id = ?", (role_id,))
    relationships = db.query("SELECT * FROM role_relationships WHERE from_role = ?", (role_id,))
    return role, permissions, relationships

# 优化后：单次 JOIN 查询
def get_role_with_details_optimized(role_id: str):
    result = db.query("""
        SELECT
            rp.*,
            GROUP_CONCAT(DISTINCT rperm.permission_id) as permissions,
            GROUP_CONCAT(DISTINCT rrel.to_role) as relationships
        FROM role_profiles rp
        LEFT JOIN role_permissions rperm ON rp.role_id = rperm.role_id
        LEFT JOIN role_relationships rrel ON rp.role_id = rrel.from_role
        WHERE rp.role_id = ?
        GROUP BY rp.role_id
    """, (role_id,))
    return result

# 批量操作优化
def save_roles_batch(roles: List[Dict]):
    """批量保存（使用事务）"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN TRANSACTION")

        for role in roles:
            cursor.execute("""
                INSERT INTO role_profiles (...) VALUES (...)
            """, role_values)

        cursor.execute("COMMIT")
    except Exception as e:
        cursor.execute("ROLLBACK")
        raise e
    finally:
        conn.close()

# 并发优化
from concurrent.futures import ThreadPoolExecutor

def process_roles_parallel(roles: List[str], max_workers: int = 4):
    """并行处理角色"""
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(process_role, role_id) for role_id in roles]
        results = [f.result() for f in futures]
    return results
```

### 3.3 缓存优化

```python
class MultiLevelCache:
    """多级缓存"""

    def __init__(self):
        self.l1_cache = {}  # 内存缓存（热数据）
        self.l2_cache = {}  # 内存缓存（温数据）
        self.l1_max_size = 100
        self.l2_max_size = 1000

    def get(self, key: str) -> Optional[Any]:
        """获取数据"""
        # L1 缓存
        if key in self.l1_cache:
            return self.l1_cache[key]

        # L2 缓存
        if key in self.l2_cache:
            value = self.l2_cache[key]
            # 提升到 L1
            self._promote_to_l1(key, value)
            return value

        return None

    def put(self, key: str, value: Any):
        """放入缓存"""
        # 直接放入 L1
        if len(self.l1_cache) >= self.l1_max_size:
            # 淘汰到 L2
            evicted_key = list(self.l1_cache.keys())[0]
            self.l2_cache[evicted_key] = self.l1_cache[evicted_key]
            del self.l1_cache[evicted_key]

            # L2 满了则淘汰
            if len(self.l2_cache) >= self.l2_max_size:
                del self.l2_cache[list(self.l2_cache.keys())[0]]

        self.l1_cache[key] = value

    def _promote_to_l1(self, key: str, value: Any):
        """提升到 L1"""
        del self.l2_cache[key]
        self.put(key, value)
```

## 4. 监控与告警

```python
class PerformanceMonitor:
    """性能监控器"""

    def __init__(self):
        self.metrics = {
            'query_time': [],
            'memory_usage': [],
            'cpu_usage': [],
            'cache_hit_rate': []
        }

    def record_query_time(self, duration: float):
        """记录查询时间"""
        self.metrics['query_time'].append(duration)

    def get_statistics(self) -> Dict:
        """获取统计信息"""
        return {
            'avg_query_time': sum(self.metrics['query_time']) / len(self.metrics['query_time']),
            'max_query_time': max(self.metrics['query_time']),
            'p95_query_time': self._percentile(self.metrics['query_time'], 95),
            'p99_query_time': self._percentile(self.metrics['query_time'], 99)
        }

    def _percentile(self, data: List[float], p: int) -> float:
        """计算百分位数"""
        sorted_data = sorted(data)
        index = int(len(sorted_data) * p / 100)
        return sorted_data[index]

class AlertManager:
    """告警管理器"""

    def __init__(self, monitor: PerformanceMonitor):
        self.monitor = monitor
        self.thresholds = {
            'avg_query_time': 100,  # ms
            'p95_query_time': 200,  # ms
            'cache_hit_rate': 0.8
        }

    def check_alerts(self) -> List[str]:
        """检查告警"""
        alerts = []
        stats = self.monitor.get_statistics()

        for metric, threshold in self.thresholds.items():
            if metric in stats:
                if stats[metric] > threshold:
                    alerts.append(f"{metric} exceeded threshold: {stats[metric]} > {threshold}")

        return alerts
```

## 5. 上线检查清单

```markdown
## 上线前检查清单

### 代码检查
- [ ] 代码评审完成
- [ ] 单元测试通过（覆盖率 > 80%）
- [ ] 集成测试通过
- [ ] 性能测试通过
- [ ] 安全测试通过

### 数据检查
- [ ] 数据迁移完成
- [ ] 数据验证通过
- [ ] 数据备份完成
- [ ] 回滚方案准备

### 环境检查
- [ ] 生产环境配置正确
- [ ] 数据库连接正常
- [ ] 依赖服务可用
- [ ] 资源配额充足

### 监控检查
- [ ] 监控系统配置完成
- [ ] 告警规则配置完成
- [ ] 日志收集正常
- [ ] 仪表板可用

### 文档检查
- [ ] 架构文档完整
- [ ] API 文档完整
- [ ] 运维文档完整
- [ ] 应急预案准备

### 团队准备
- [ ] 团队培训完成
- [ ] 值班安排确定
- [ ] 沟通渠道畅通
- [ ] 应急联系人确定
```

---

**文档版本**：v1.0
**创建日期**：2026-03-02
**作者**：克里斯 (Chris)
