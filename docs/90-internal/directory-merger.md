# 目录合并说明

## 合并记录

### 2026-03-26 更新

| 原目录 | 新位置 | 状态 | 原因 |
|--------|--------|------|------|
| `services/` | `organs/D-Memory/organs/services/` | ✅ 已移动 | 服务应属于 D-Memory 域 |

### 2026-03-25 合并概览

为了简化项目结构，合并了冗余目录，减少根目录复杂度。共合并 4 个目录到合适的子目录。

### 合并详情

| 原目录 | 新位置 | 状态 | 原因 |
|--------|--------|------|------|
| `conf/` | `config/cluster/` | ✅ 已合并 | 配置集中管理，conf 仅含多实例配置 |
| `examples/` | `demos/examples/root/` | ✅ 已合并 | 示例代码统一归入 demos 目录 |
| `blueprint/` | `docs/20-architecture/blueprint/` | ✅ 已合并 | 架构蓝图属于文档范畴 |
| `analysis/` | `docs/15-research/analysis/` | ✅ 已合并 | 分析报告属于研究文档 |
| `services/` | `organs/D-Memory/organs/services/` | ✅ 已移动 | 知识库服务应属于 D-Memory 域 |

### 保持独立的目录

| 目录 | 说明 |
|------|------|
| `config/` | 主配置目录（大量代码硬编码引用）|
| `demos/` | 演示脚本目录（测试代码硬编码引用）|
| `tests/` | 测试代码目录 |
| `nucleus/` `organs/` `bin/` | 核心代码目录 |

### 硬编码引用检查

#### config/ 目录引用点
- `nucleus/Z-Core/L0-Genome/path_resolver.py:53` - `cls.get_root() / "config"`
- `nucleus/interfaces/diagnostics.py:152` - `Path("config")`
- `nucleus/interfaces/diagnostics.py:340` - `Path("config") / "roles"`
- `organs/D-Logos/organs/context_compiler.py:63` - "config" 常量
- `organs/D-Logos/organs/llm_intelligent_assistant.py:468` - 正则匹配

#### demos/ 目录引用点
- `tests/unit/test_demo_bootstrap_hygiene.py` - 多处硬编码路径
- `bin/devtools/governance/authority_chain_enforcer.py` - "demos": "demos/AGENTS.md"
- `bin/devtools/governance/scanners/structure_scanner.py` - "demos"

### 验证命令

```bash
# 检查 config/cluster/ 结构
ls -la config/cluster/

# 检查 demos/examples/root/ 结构
ls -la demos/examples/root/

# 检查 docs/20-architecture/blueprint/
ls -la docs/20-architecture/blueprint/

# 检查 docs/15-research/analysis/
ls -la docs/15-research/analysis/

# 验证原目录已删除
ls -d conf examples blueprint analysis 2>/dev/null || echo "✅ 原目录已删除"

# 统计根目录减少数量
echo "合并前目录数: 17"
echo "合并后目录数: $(ls -d */ 2>/dev/null | wc -l)"
```

### 根目录结构对比

**合并前 (17个目录):**
```
analysis/  bin/  blueprint/  conf/  config/  conductor/
data/  demos/  deployment/  docs/  examples/  logs/
memory/  monitoring/  nucleus/  organs/  tests/
```

**合并后 (13个目录):**
```
     bin/          config/  conductor/  data/
demos/  deployment/  docs/      logs/       memory/
monitoring/  nucleus/  organs/     tests/
```

**减少 4 个根目录，简化 23.5%！**
