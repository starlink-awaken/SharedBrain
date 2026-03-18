# D_KnowledgeIntegration

知识架构集成模块 - 将D_Harvest收割的外部知识集成到SharedBrain系统中。

## 目录结构

```
D_KnowledgeIntegration/
├── __init__.py              # 模块入口
├── core/                    # 核心数据模型和接口
├── services/                # 知识查询、时效性管理等服务
├── api/                     # RESTful API端点
├── tests/                   # 测试套件
│   ├── conftest.py          # pytest配置和fixtures
│   └── test_example.py      # 示例测试
└── README.md                # 本文件
```

## 测试

运行测试：
```bash
pytest organs/D_KnowledgeIntegration/tests/ -v
```

运行带覆盖率的测试：
```bash
pytest organs/D_KnowledgeIntegration/tests/ --cov=organs/D_KnowledgeIntegration --cov-report=html
```

## 开发状态

| 组件 | 状态 | 优先级 |
|------|------|--------|
| 项目结构 | ✅ 完成 | - |
| 测试框架 | ✅ 完成 | - |
| KnowledgeQueryService | ⏳ 待实现 | P0 |
| FreshnessManager | ⏳ 待实现 | P0 |
| EnhancedContextInjector | ⏳ 待实现 | P0 |
| PatternExtractor | ⏳ 待实现 | P1 |
| BehaviorOptimizer | ⏳ 待实现 | P1 |
