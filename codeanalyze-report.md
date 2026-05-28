# 代码分析报告 — SharedBrain
> 生成时间: ... | 路径: /Users/xiamingxing/Workspace/SharedBrain

## 📦 项目概览
- Python 文件: 40,890
- 源码行数: ~1,037,778
- 目录总文件: 91,526

## 🌐 Graphify 语义图谱
  ✅ **214,042** 实体 / **0** 关系
    - Unknown: 214,042

## 🧬 CRG (Code Review Graph)
  ✅ **3,931** 文件 / **51,433** 节点 / **337,234** 边
  🔍 零 LLM 成本，纯 Tree-sitter AST 解析
  💡 在对话中使用 `codegraph_search` / `codegraph_callers` 查询

## 🔗 GitNexus 依赖图
  ✅ 索引完成
    - 节点: 139,159
    - 边: 228,973
    - 社区: 2848
    - 执行流: 300
  💡 在对话中使用 `gitnexus_impact` / `gitnexus_query` 查询

## 🔍 Serena 符号级分析
  ✅ 可用
  🔧 12 个 MCP 工具: find_symbol, find_referencing_symbols, find_implementations, find_declaration, get_symbols_overview, get_diagnostics_for_file
    ... 还有 6 个
  💡 在对话中直接调用 MCP 工具进行符号级查询

## 💡 建议
  ✅ 所有推荐工具已就绪

## 🔬 洞察分析
  ⚠️ **[代码规模]** 超大文件 (5 个 >100KB)
    demos/full_system_demo.py (139KB)
    docs/archive/legacy_20260428/demos/full_system_demo.py (139KB)
    site/archive/legacy_20260428/demos/full_system_demo.py (139KB)
  💡 **[代码异常]** 空文件 (24 个)
    bin/devtools/architecture/__init__.py
    organs/D_Continuity/__init__.py
    organs/D_Continuity/organs/__init__.py
  🔴 **[文档覆盖]** 文档覆盖率: 15% (440/3000)
    文件无模块级文档
  🔴 **[架构]** 层级依赖违规 (5 处)
    nucleus/Z-Microkernel/constants/database_config.py 反向依赖: 器官依赖微内核 (nucleus/Z-Microkernel → organs)
    nucleus/Z-Microkernel/engine/metrics_oracle.py 反向依赖: 器官依赖微内核 (nucleus/Z-Microkernel → organs)
    nucleus/Z-Microkernel/engine/self_healer.py 反向依赖: 器官依赖微内核 (nucleus/Z-Microkernel → organs)
  ⚠️ **[代码安全]** 不安全模式 (5 处)
    sys.path 修改: bin/bos_cli/bootstrap.py
    sys.path 修改: bin/bos_daemon/bootstrap.py
    sys.path 修改: bin/devtools/architecture/architecture_consolidation.py
  💡 **[依赖健康]** 依赖密度: 1.65 (228973 边/139159 节点)
    边/节点比: 1.65
  💡 **[模块分析]** 社区数: 2848
    2848 个功能模块/社区，平均 48 节点/社区

---
> 由 codeanalyze v0.3.0 生成