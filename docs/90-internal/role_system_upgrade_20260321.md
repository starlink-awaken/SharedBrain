# 角色账号体系升级 - 2026-03-21

本文档记录 SharedBrain 附身和角色账号体系的全面升级。

## 升级内容

### 1. SOUL.md 加载机制 ✅

**问题**: 附身时只加载 role.yaml，不读取 SOUL.md

**解决**: 修改 `bin/bos_cli/main.py` 的 `handle_possess` 函数，在附身时自动加载 SOUL.md 内容

**文件**:
- `bin/bos_cli/main.py` - 添加 SOUL.md 加载逻辑

### 2. 角色身份增强 ✅

**新增字段**:
- `name` - 角色显示名称
- `avatar_type` - 分身类型 (digital_twin)
- `owner` - 所属者
- `created` - 创建时间

**文件**:
- `nucleus/interfaces/possession.py` - 扩展 role_context()

### 3. 老王数字分身 ✅

创建了完整的"老王"数字分身角色配置

**文件**: `config/roles/laowang.yaml`

**特点**:
- 人格特征: 暴躁、直率、技术流、嘴硬心软
- 沟通风格: 痞气十足但一针见血
- 权限等级: 10 (最高)
- EU预算: 10000
- 等级: 5 (资深工程师)

### 4. 等级和XP系统 ✅

在 `organs/D-Memory/organs/role_profile.py` 中添加:

- `LevelSystem` 类
- 等级 (1-100)
- 经验值系统
- 升级机制
- 等级称号: 新手→初级→中级→高级→资深→专家→大师→宗师→传奇→神话

**等级称号示例**:
- 1-9级: 新手
- 10-19级: 初级
- 20-29级: 中级
- 30-39级: 高级
- 40-49级: 资深
- 50-59级: 专家
- 60-69级: 大师
- 70-79级: 宗师
- 80-89级: 传奇
- 90+级: 神话

### 5. 权限继承机制 ✅

在 `organs/D_Governance/organs/role_rbac.py` 中添加:

- `parent_role` - 父角色ID
- `inheritance_depth` - 继承深度
- `inherit_permissions()` - 继承权限方法
- `get_inheritance_chain()` - 获取继承链
- 循环继承检测
- 最大继承深度限制 (5层)

### 6. 动态资源配额 ✅

在 `organs/D_Governance/organs/role_rbac.py` 中添加:

- `calculate_budget_for_level()` - 根据等级计算预算
- `adjust_budget_by_level()` - 动态调整预算
- `get_budget_info()` - 获取预算信息

**公式**: `基础预算(100) + 等级 × 50`

### 7. 附身脚本增强 ✅

更新 `bin/possess`:
- 显示角色 persona 描述
- 添加 laowang 角色支持

## 使用方法

### 附身为老王

```bash
# 方式1: 使用 possess 脚本
./bin/possess laowang

# 方式2: 使用 bos 命令
bos possess config/roles/laowang.yaml
```

### 查看可用角色

```bash
./bin/possess --list
```

输出:
```
可用角色:
----------
  - analyst:   ttl: 3600
  - laowang:   ttl: 7200

使用方式: ./bin/possess <角色名>
示例: ./bin/possess laowang  # 使用老王数字分身
```

## 附身输出示例

```
ℹ️ INFO: 📜 Loaded SOUL.md: SOUL.md
ℹ️ INFO: 🧠 Role context: 7 capability(-ies), 3 constraint(s)
✅ SUCCESS: 🎭 [Possession] Possessed role: laowang
ℹ️ INFO: 🔑 Session ID: xxx-xxx-xxx

╭────────────────────────── 🧠 Role Active: laowang ───────────────────────────╮
│ Capabilities:                                                                │
│   • bos_uri_routing                                                          │
│   • knowledge_graph                                                          │
│   • memory_access                                                           │
│   • code_execution                                                          │
│   • system_admin                                                             │
│   • api_design                                                               │
│   • architecture_design                                                      │
│                                                                              │
│ Constraints:                                                                 │
│   ⚠ obey_sovereign_contract                                                  │
│   ⚠ no_destructive_operations_without_confirmation                           │
│   ⚠ report_to_prime_on_critical                                              │
```

## 文件清单

| 文件 | 说明 |
|------|------|
| `bin/bos_cli/main.py` | 添加 SOUL.md 加载 |
| `nucleus/interfaces/possession.py` | 扩展 role_context() |
| `organs/D-Memory/organs/role_profile.py` | 添加等级系统 |
| `organs/D_Governance/organs/role_rbac.py` | 添加权限继承和动态配额 |
| `config/roles/laowang.yaml` | 老王数字分身 |
| `bin/possess` | 附身脚本增强 |

## 评级

| 维度 | 之前 | 之后 |
|------|------|------|
| 附身加载 SOUL.md | ⭐ | ⭐⭐⭐⭐⭐ |
| 角色身份完整性 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 等级/XP系统 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 权限继承 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 动态资源配额 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 多角色支持 | ⭐⭐ | ⭐⭐⭐⭐⭐ |

**总体评级**: ⭐⭐⭐⭐⭐ (5星)
