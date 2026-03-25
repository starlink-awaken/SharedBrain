# GitHub工作流与自动化流程

**项目**: Digital-Life Evolution
**版本控制**: Git + GitHub
**分支策略**: GitFlow简化版
**CI/CD**: GitHub Actions

---

## 🌳 分支策略

### 分支结构

```
main (生产环境)
  ↑ 只有经过完整验证的合并
  │
  develop (开发集成)
    ↑ 所有功能开发的集成分支
    │
    ├── feature/phase-1-incubator
    ├── feature/phase-1-template
    ├── feature/phase-1-umbilical
    ├── feature/phase-2-lifecycle
    ├── feature/phase-2-inheritance
    ├── feature/phase-3-retrotranscription
    ├── feature/phase-3-codegen
    ├── feature/phase-4-hunger-growth
    ├── feature/phase-4-differentiation
    ├── hotfix/critical-bug-123
    └── release/v6.0.0-alpha
```

### 分支命名规范

**功能分支**:
```
feature/<phase>-<module>-<short-desc>

示例:
feature/phase-1-incubator-core
feature/phase-1-umbilical-protocol
feature/phase-2-lifecycle-engine
feature/phase-3-retrotranscription
feature/phase-4-hunger-growth
```

**修复分支**:
```
hotfix/<component>-<issue-id>

示例:
hotfix/incubator-race-condition
hotfix/umbilical-memory-leak
```

**发布分支**:
```
release/v<version>-<milestone>

示例:
release/v6.0.0-phase1
release/v6.0.0-phase2
```

---

## 🔀 工作流程

### 1. 功能开发流程

```mermaid
graph LR
    A[开始任务] --> B[创建feature分支]
    B --> C[开发+测试]
    C --> D[提交PR到develop]
    D --> E{CI检查}
    E -->|通过| F[Code Review]
    E -->|失败| G[修复]
    G --> E
    F --> H{Review通过}
    H -->|是| I[合并到develop]
    H -->|否| J[修改]
    J --> D
```

### 2. Phase发布流程

```mermaid
graph LR
    A[Phase完成] --> B[创建release分支]
    B --> C[集成测试]
    C --> D[修复bug]
    D --> C
    C --> E{测试通过}
    E -->|是| F[合并到main]
    E -->|否| D
    F --> G[打tag]
    G --> H[部署到生产]
```

### 3. Hotfix流程

```mermaid
graph LR
    A[发现生产bug] --> B[从main创建hotfix分支]
    B --> C[修复+测试]
    C --> D[PR到main]
    D --> E[快速review]
    E --> F[合并到main]
    F --> G[打tag]
    G --> H[紧急部署]
    H --> I[回merge到develop]
```

---

## 📝 Pull Request模板

### PR描述模板

```markdown
## 📋 变更概述

<!-- 一句话描述这个PR的目的 -->

**Phase**: [ ] Phase 1 [ ] Phase 2 [ ] Phase 3 [ ] Phase 4
**类型**: [ ] 新功能 [ ] Bug修复 [ ] 重构 [ ] 文档 [ ] 测试
**影响范围**: <!-- 受影响的模块/组件 -->

## 🎯 实现细节

### 主要变更

- [ ] 变更1描述
- [ ] 变更2描述
- [ ] 变更3描述

### 技术亮点

<!-- 任何值得注意的技术决策或实现 -->

## 🧪 测试

### 单元测试
- [ ] 新增单元测试通过
- [ ] 测试覆盖率 >85%

### 集成测试
- [ ] 集成测试通过
- [ ] 手动测试验证

### 性能测试 (如适用)
- [ ] 性能基准测试通过
- [ ] 无明显性能回退

## 📸 证据

### 截图/演示
<!-- 如果是UI变更，提供截图或GIF -->

### 测试输出
<!-- 附上关键测试通过的输出 -->

## 📚 文档

- [ ] 代码注释完整
- [ ] API文档更新 (如适用)
- [ ] README/设计文档更新 (如适用)

## ✅ Checklist

- [ ] 遵循代码规范
- [ ] 通过所有CI检查
- [ ] 无合并冲突
- [ ] 自我review代码
- [ ] 更新相关文档

## 🔗 相关链接

- **Issue**: #123
- **设计文档**: [链接]
- **架构评审**: [ARB Review链接]

## 💬 Review要点

<!-- 希望reviewer关注的方面 -->
1. 配置继承逻辑是否正确？
2. 脐带协议的错误处理是否完善？
3. Docker资源限制是否合理？

---

**Keep PR size small**: 如果PR太大，请拆分成多个小PR
**One commit per PR**: 除非是hotfix，否则请squash commits
```

---

## 🤖 CI/CD配置

### GitHub Actions工作流

**.github/workflows/ci.yml**:
```yaml
name: CI Pipeline

on:
  push:
    branches: [ develop, main, 'feature/**', 'hotfix/**' ]
  pull_request:
    branches: [ develop, main ]

jobs:
  lint:
    name: Code Linting
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -e .[dev]
          pip install ruff black mypy

      - name: Run ruff
        run: ruff check . --output-format=github

      - name: Run black
        run: black --check .

      - name: Run mypy
        run: mypy organs/

  test:
    name: Unit Tests
    runs-on: ubuntu-latest
    needs: lint
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -e .[dev]
          pip install pytest pytest-cov pytest-asyncio

      - name: Run unit tests
        run: |
          pytest tests/unit/ \
            --cov=organs \
            --cov=nucleus \
            --cov-report=xml \
            --cov-report=html \
            --junitxml=test-results.xml

      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v4
        with:
          files: ./coverage.xml
          flags: unittests
          name: codecov-umbrella

      - name: Archive test results
        uses: actions/upload-artifact@v4
        with:
          name: test-results
          path: test-results.xml

      - name: Archive coverage report
        uses: actions/upload-artifact@v4
        with:
          name: coverage-report
          path: htmlcov/

  integration-test:
    name: Integration Tests
    runs-on: ubuntu-latest
    needs: test
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -e .[dev]
          pip install pytest pytest-asyncio docker

      - name: Build Docker image
        run: |
          docker build -t sharedbrain:test -f deployment/docker/Dockerfile.prod .

      - name: Run integration tests
        run: |
          docker run -d --name bos-test sharedbrain:test
          sleep 30
          pytest tests/integration/ \
            --junitxml=integration-test-results.xml

      - name: Archive integration test results
        uses: actions/upload-artifact@v4
        with:
          name: integration-test-results
          path: integration-test-results.xml

  security-scan:
    name: Security Scan
    runs-on: ubuntu-latest
    needs: lint
    steps:
      - uses: actions/checkout@v4

      - name: Run Bandit
        run: |
          pip install bandit
          bandit -r organs/ nucleus/

      - name: Run Safety
        run: |
          pip install safety
          safety check --continue-on-error

  build:
    name: Build Docker Image
    runs-on: ubuntu-latest
    needs: [test, integration-test]
    if: github.event_name == 'push' && github.ref == 'refs/heads/develop'
    steps:
      - uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Login to Container Registry
        uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Build and push
        uses: docker/build-push-action@v5
        with:
          context: .
          file: deployment/docker/Dockerfile.prod
          push: true
          tags: |
            ghcr.io/${{ github.repository }}:latest
            ghcr.io/${{ github.repository }}:${{ github.sha }}

  notify:
    name: Notify Status
    runs-on: ubuntu-latest
    needs: [lint, test, integration-test, security-scan]
    if: always()
    steps:
      - name: Send Slack notification
        uses: 8398a7/action-slack@v3
        with:
          status: ${{ job.status }}
          text: |
            Pipeline ${{ job.status }}
            Repository: ${{ github.repository }}
            Branch: ${{ github.ref }}
            Commit: ${{ github.sha }}
          webhook_url: ${{ secrets.SLACK_WEBHOOK }}
```

---

## 🔐 安全策略

### 分支保护规则

**main分支**:
- ✅ 需要PR review (至少2人批准)
- ✅ 需要通过所有CI检查
- ✅ 需要ARB批准 (架构变更)
- ✅ 不允许push，只能通过PR合并
- ✅ 需要up-to-date分支

**develop分支**:
- ✅ 需要PR review (至少1人批准)
- ✅ 需要通过所有CI检查
- ✅ 不允许force push
- ✅ 需要up-to-date分支

### 提交规范

**Conventional Commits**:
```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**类型**:
- `feat`: 新功能
- `fix`: Bug修复
- `docs`: 文档更新
- `style`: 代码格式化
- `refactor`: 重构
- `perf`: 性能优化
- `test`: 测试相关
- `chore`: 构建/工具链相关

**示例**:
```
feat(phase1): add OrganIncubator.spawn_instance()

- Implement configuration inheritance
- Add Docker provisioning
- Establish umbilical connection

Closes #123
```

---

## 📦 发布流程

### 自动化发布

**.github/workflows/release.yml**:
```yaml
name: Release Pipeline

on:
  push:
    tags:
      - 'v*'

jobs:
  create-release:
    name: Create GitHub Release
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Generate changelog
        id: changelog
        run: |
          echo "## Changelog" > changelog.md
          git log --pretty="- %s" $(git describe --tags --abbrev=0 HEAD^)..HEAD >> changelog.md

      - name: Create Release
        uses: softprops/action-gh-release@v2
        with:
          files: |
            deployment/docker/*.sh
            docs/api/*.md
          body_path: changelog.md
          draft: false
          prerelease: false
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

  deploy-production:
    name: Deploy to Production
    runs-on: ubuntu-latest
    needs: create-release
    environment:
      name: production
      url: https://api.sharedbrain.ai
    steps:
      - name: Deploy to production
        run: |
          echo "Deploying ${{ github.ref_name }} to production..."
          # 实际部署命令
```

### 版本号规范

**语义化版本**:
```
MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]

示例:
v6.0.0      - Phase 1完成
v6.1.0      - Phase 2完成
v6.2.0      - Phase 3完成
v6.3.0      - Phase 4完成
v6.3.1      - Bug修复
v7.0.0-alpha - v7.0.0预览
```

---

## 🧪 测试自动化

### 测试矩阵

**单元测试**:
- 时机: 每次push和PR
- 范围: tests/unit/
- 要求: 覆盖率 >85%

**集成测试**:
- 时机: PR到develop时
- 范围: tests/integration/
- 要求: 所有通过

**E2E测试**:
- 时机: merge到main前
- 范围: tests/e2e/
- 要求: 关键流程通过

**性能测试**:
- 时机: 每周
- 范围: tests/performance/
- 要求: 达到基准

### 测试环境

```
┌─────────────────────────────┐
│  GitHub Actions (CI)         │
│  ┌─────────────────────┐    │
│  │ Unit Tests           │    │
│  │ Integration Tests    │    │
│  │ Security Scan        │    │
│  └─────────────────────┘    │
└────────────┬────────────────┘
             │
    ┌────────▼────────┐
    │  Staging        │
    │  (Pre-production)│
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │  Production     │
    │  (Canary deploy)│
    └─────────────────┘
```

---

## 📈 质量门禁

### 必须通过的质量门禁

**代码质量**:
- [ ] Linting无错误
- [ ] 单元测试覆盖率 >85%
- [ ] 集成测试100%通过
- [ ] Security scan无高危漏洞

**性能要求**:
- [ ] 响应时间 <200ms (P95)
- [ ] 吞吐量 >1000 req/s
- [ ] 内存增长 <100MB/hour

**功能要求**:
- [ ] 所有验收标准满足
- [ ] 无已知P0/P1缺陷
- [ ] 文档完整更新

### 紧急发布流程

**条件**:
- 生产环境P0级bug
- 数据丢失风险
- 严重安全漏洞

**流程**:
1. 创建hotfix分支
2. 快速修复+关键测试
3. ARB快速review (1小时内)
4. 直接合并到main
5. 立即打tag发布
6. 事后补完整测试和review

---

## 📊 监控和告警

### CI/CD监控指标

**关键指标**:
- CI成功率 (目标: >95%)
- 平均构建时间 (目标: <10min)
- 部署频率 (目标: 每周2-3次)
- 回滚率 (目标: <5%)

**告警规则**:
- CI连续失败3次 → Page相关人员
- 部署失败 → Slack通知
- 安全漏洞扫描发现 → Email+Slack

---

## 🔄 迭代流程

### 持续改进机制

**每周回顾**:
- 团队回顾会议
- CI/CD效率分析
- 流程瓶颈识别

**月度优化**:
- 工具链升级
- 流程调整
- 自动化增强

---

*工作流版本: v1.0*
*创建日期: 2026-03-20*
*下次审查: 每季度*
*维护者: DevOps Team*
