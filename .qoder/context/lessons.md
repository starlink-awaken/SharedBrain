---
updated_at: 2026-03-13
tags: [lessons, immune-system, anti-patterns]
---

# 🛡️ 免疫系统 (Lessons Learned & Anti-Patterns)

> "A smart system makes a mistake, learns from it, and never makes that mistake again."

**TL;DR**: 格式 `[领域] 反面模式 → 优雅解法`，每次任务闭环必须更新

---

## I. 自动写入要求 (Auto-Update Rule)

**格式规范**:
```markdown
### 🔴 [领域] 反面模式 (Anti-Pattern) → 优雅解法 (Elegant Solution)

- **Anti-Pattern**: [问题描述]
- **Root Cause**: [根本原因]
- **Elegant Solution**: [解决方案]
- **Prevention**: [预防措施]
```

**强制协议**:
- 任务闭环时必须更新
- 新教训追加到文件末尾
- 标记优先级（🔴 Critical, 🟠 High, 🟡 Medium）

---

## II. 核心法则 (Universal Lessons)

### 🔴 [Global] 幻觉依赖防御

- **Anti-Pattern**: 臆想外部模块的接口，导致 `MethodNotFound` 或类型错误
- **Root Cause**: 未查阅真实代码就假设 API 签名
- **Elegant Solution**: 
  1. 调用陌生接口前先用 `grep` 或 IDE 搜索真实定义
  2. 阅读 `__init__.py` 确认导出内容
  3. 编写类型测试验证假设
- **Prevention**: 
  ```bash
  # 查找函数定义
  grep -r "def target_function" src/
  
  # 查看模块导出
  python -c "import module; print(dir(module))"
  ```

---

### 🔴 [Architecture] 避免过度工程

- **Anti-Pattern**: 为当前单一需求提前抽象复杂的工厂模式/策略模式
- **Root Cause**: "可能未来需要"的恐惧驱动设计
- **Elegant Solution**: 
  1. 坚守 YAGNI 原则
  2. 做最简实现直到测试通过
  3. 同样逻辑第三次出现时再重构
- **Prevention**: 
  ```markdown
  决策树:
  需求来了 → 最简实现 → 测试通过 → 提交
                  ↓
           同样逻辑第三次出现？
                  ↓
              是 → 重构抽象
              否 → 保持现状
  ```

---

### 🔴 [Security] 硬编码凭证

- **Anti-Pattern**: 将 API Key、数据库密码写入代码
- **Root Cause**: 开发便利性优先于安全性
- **Elegant Solution**: 
  1. 使用环境变量：`os.getenv("API_KEY")`
  2. 使用密钥管理服务（如 AWS Secrets Manager）
  3. `.env` 文件必须加入 `.gitignore`
- **Prevention**: 
  ```python
  # ❌ WRONG
  API_KEY = "sk-1234567890abcdef"
  
  # ✅ CORRECT
  import os
  API_KEY = os.getenv("API_KEY")
  if not API_KEY:
      raise ConfigurationError("API_KEY environment variable required")
  ```

---

### 🟠 [Testing] 测试覆盖不足

- **Anti-Pattern**: 只写快乐路径测试，忽略边界情况和异常处理
- **Root Cause**: 赶工期或低估风险
- **Elegant Solution**: 
  1. 使用测试矩阵覆盖边界值
  2. 必须测试异常分支
  3. 关键业务逻辑覆盖率 > 90%
- **Prevention**: 
  ```python
  # ❌ WRONG: 只测快乐路径
  def test_divide():
      assert divide(10, 2) == 5
  
  # ✅ CORRECT: 覆盖边界和异常
  def test_divide_comprehensive():
      # Happy path
      assert divide(10, 2) == 5
      
      # Edge cases
      assert divide(0, 5) == 0
      assert divide(-10, 2) == -5
      
      # Exception handling
      with pytest.raises(ZeroDivisionError):
          divide(10, 0)
  ```

---

### 🟠 [Performance] N+1 查询问题

- **Anti-Pattern**: 循环中执行数据库查询
- **Root Cause**: 忽视 ORM 的懒加载陷阱
- **Elegant Solution**: 
  1. 使用 `select_related()` / `joinedload()` 预加载
  2. 批量查询代替循环查询
  3. 添加查询性能监控
- **Prevention**: 
  ```python
  # ❌ WRONG: N+1 查询
  for user in users:
      posts = Post.query.filter_by(user_id=user.id).all()
  
  # ✅ CORRECT: 预加载关联数据
  from sqlalchemy.orm import joinedload
  users = User.query.options(joinedload(User.posts)).all()
  ```

---

### 🟠 [Code Quality] 魔法数字和字符串

- **Anti-Pattern**: 代码中直接使用未解释的数字和字符串
- **Root Cause**: 懒惰或缺乏命名意识
- **Elegant Solution**: 
  1. 提取为命名常量
  2. 使用枚举类型
  3. 添加注释说明来源
- **Prevention**: 
  ```python
  # ❌ WRONG
  if status == 2:
      timeout = 30
      retry(3)
  
  # ✅ CORRECT
  class TaskStatus(Enum):
      PENDING = 0
      RUNNING = 1
      COMPLETED = 2
      FAILED = 3
  
  TIMEOUT_SECONDS = 30
  MAX_RETRY_ATTEMPTS = 3
  
  if status == TaskStatus.COMPLETED:
      timeout = TIMEOUT_SECONDS
      retry(MAX_RETRY_ATTEMPTS)
  ```

---

### 🟡 [Git] 巨型提交

- **Anti-Pattern**: 一次提交包含多个不相关的改动
- **Root Cause**: 未及时拆分任务或懒惰
- **Elegant Solution**: 
  1. 使用 `git add -p` 分块暂存
  2. 遵循 Conventional Commits
  3. 每个提交只做一件事
- **Prevention**: 
  ```bash
  # ❌ WRONG
  git commit -m "update code"
  # 包含：feat + fix + refactor + style
  
  # ✅ CORRECT
  git add -p  # 交互式分块
  git commit -m "feat: add user authentication"
  git commit -m "fix: resolve race condition in ledger"
  git commit -m "refactor: extract validation logic"
  ```

---

### 🟡 [Documentation] 缺失或过时文档

- **Anti-Pattern**: 代码已变更但文档未更新
- **Root Cause**: 文档被视为"可选"
- **Elegant Solution**: 
  1. 代码即文档（自解释命名）
  2. 复杂逻辑必须写注释
  3. API 变更同步更新 OpenAPI spec
- **Prevention**: 
  ```markdown
  文档检查清单:
  - [ ] README.md 是否反映最新功能？
  - [ ] API 文档是否与代码一致？
  - [ ] 架构图是否包含新组件？
  - [ ] 部署流程是否更新？
  ```

---

## III. 项目特定教训 (Project-Specific)

### SharedBrain B-OS

#### 🔴 [B-OS] 反向导入违规

- **Anti-Pattern**: `organs` 层直接 import `nucleus` 内部模块
- **Root Cause**: 忽视层级依赖箭头
- **Elegant Solution**: 
  1. 严格遵守 `organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core`
  2. 跨域调用使用 `bos://` URI
  3. 使用 `pylint` 检测反向导入
- **Prevention**: 
  ```python
  # ❌ WRONG: 反向导入
  from nucleus.Z_Core.laws import SomeLaw
  
  # ✅ CORRECT: 通过路由层
  await self.call_uri("bos://Z-Microkernel/route", {...})
  ```

---

#### 🟠 [B-OS] Organ 未继承 BaseMembrane

- **Anti-Pattern**: 直接使用裸 Organ 类
- **Root Cause**: 不熟悉框架规范
- **Elegant Solution**: 
  1. 所有 Organ 必须继承 `BaseMembrane`
  2. 实现必需的钩子方法
  3. 参考 `D-Gateway` 示例
- **Prevention**: 
  ```python
  # ❌ WRONG
  class MyOrgan:
      def process(self): ...
  
  # ✅ CORRECT
  from organs.D_Gateway.membrane import BaseMembrane
  
  class MyOrgan(BaseMembrane):
      def process(self): ...
  ```

---

#### 🟡 [B-OS] 缺少 YAML Frontmatter

- **Anti-Pattern**: 新建 `.py` 文件未带头部元数据
- **Root Cause**: 忽视项目规范
- **Elegant Solution**: 
  1. 使用代码模板生成器
  2. IDE 片段自动插入
  3. CI 检查 frontmatter
- **Prevention**: 
  ```python
  # ✅ REQUIRED: 文件头部
  ---
  type: Service
  layer: L1
  domain: shared-brain-bos
  status: ACTIVE
  updated: 2026-03-13
  ---
  ```

---

## IV. 经验复用机制

### Rumination Protocol (反刍协议)

**任务闭环后必须执行：**

1. **免疫更新**: 追加教训到本文件
2. **新知提炼**: 将新库/工作流写入 `.qoder/skills/`
3. **文档校验**: 运行 `context_compiler --validate`

### 教训检索

**遇到问题时先搜索本文件：**
```bash
# 搜索相关教训
grep -i "N+1" .qoder/context/lessons.md
grep -i "魔法数字" .qoder/context/lessons.md
```

---

## V. 统计与趋势

| 优先级 | 数量 | 趋势 |
|--------|------|------|
| 🔴 Critical | 4 | ↓ 下降 |
| 🟠 High | 4 | → 稳定 |
| 🟡 Medium | 4 | ↑ 增加（好事，说明在记录细节） |

**本月重点改进**:
- ✅ 消除所有硬编码凭证
- ✅ 提升测试覆盖率至 85%
- 🎯 下月目标：零魔法数字

---

**参考**:
- `~/.ai/lessons.md` - AICodex 教训集
- `.qoder/QODER.md` - 总纲
- `.qoder/architecture.md` - 架构原则
