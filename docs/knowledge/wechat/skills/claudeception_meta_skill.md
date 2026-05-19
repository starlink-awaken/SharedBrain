---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Claudeception Skill——让Claude Code自动积累开发经验

## 核心观点

**一句话总结**：Claudeception 是一个 Meta-Skill（元技能），能自动将开发过程中的踩坑经验转化为可复用的技能库，让 AI 在解决问题的同时实现"经验固化"，下次遇到相似场景直接命中。

## 背景问题

作为开发者，我们最浪费的时间往往不是写代码本身，而是重复解决那些曾经遇到过的问题。同样的依赖冲突、相同的构建错误、类似的边缘 case，每隔一段时间就会再次出现。

## 方法简介

### 学术背景

Claudeception 的设计灵感来源于 Agent 领域的几个经典研究：

1. **Voyager（2023）：代码即技能的先驱**
   - 不依赖模型微调，而是通过编写、执行和迭代 JavaScript 代码来掌握新技能
   - 代码片段被存入向量数据库，构成可复用的技能库

2. **Reflexion（2023）：语言强化机制**
   - 当 Agent 失败时，不只是收到负分，而是强制生成"自我反思"
   - 将试错过程中的隐性信息转化为显性的语言反馈

3. **CASCADE（2024）：元能力进化**
   - Agent 可以通过网络搜索、代码提取和内省来自主掌握复杂工具
   - 强调递归式的自我增强能力

4. **SEAgent（2025）：陌生环境学习**
   - 通过 World State Model 和 Curriculum Generator 进行自主探索
   - 强调"从经验中学习"（Learning from Experience）

### 自动触发条件

Claudeception 在以下情况会自动激活：

1. **非显而易见的调试**：解决方案需要深入调查，且文档中找不到
2. **错误解决**：错误消息具有误导性，根本原因不明显
3. **变通方案**：发现了工具/框架限制的绕过方法
4. **配置洞察**：发现了项目特定的非标准配置
5. **试错成功**：尝试多种方法后才找到解决方案

### 提取流程

1. **语义分析**：回顾对话历史，提取核心因果关系
2. **网络验证**（可选）：搜索最新最佳实践，确保知识不过时
3. **结构化写入**：生成标准化的 Markdown 技能文件

## 实战案例

### 案例 1：Next.js 服务端错误调试

**问题现象**：页面显示"Internal Server Error" (500)，浏览器控制台无错误信息，网络请求显示 500 但响应体为空。

**错误诊断**：这是典型的服务端渲染（SSR）错误——错误栈只会打印在服务端日志中。

**解决方案**：
```typescript
export async function getServerSideProps(context) {
  try {
    const data = await fetchSomething();
    return { props: { data } };
  } catch (error) {
    // 关键：在服务端日志打印错误，同时优雅降级
    console.error('getServerSideProps error:', error);
    return { props: { error: error.message } };
  }
}
```

### 案例 2：Serverless 环境下的 Prisma 连接池耗尽

**问题现象**：本地正常，部署到 Vercel/AWS Lambda 后高峰期频繁出现连接超时。

**根本原因**：Serverless 函数冷启动时会创建新实例，每个实例都初始化新的 Prisma Client，并发量增加时连接数被撑爆。

**解决方案**：
- 方案 A：使用连接池服务（pgbouncer）
- 方案 B：限制单实例连接数（connection_limit = 5）
- 方案 C：开发环境单例模式防止 Hot Reload 导致连接泄露

### 案例 3：TypeScript 循环依赖

**问题现象**：TypeScript 编译通过，运行时崩溃，交换 import 语句顺序错误可能消失或转移。

**检测工具**：
```bash
madge --circular --extensions ts,tsx src/
```

**重构策略**：
1. 提取共享接口
2. 依赖注入
3. 使用 import type（仅用于类型检查，运行时会被擦除）

## 技能质量标准

在提取技能时，需要满足以下标准：

- **可复用**：对未来任务有帮助，而非仅针对本次实例
- **非平凡**：是需要发现的知识，而非简单查阅文档即可
- **具体**：能准确描述触发条件和解决方案
- **已验证**：解决方案实际有效，而非理论可行

## 关键创新

Claudeception 不需要庞大的向量数据库，也不需要昂贵的微调流程。它只是忠实地记录在调试过程中发现的关键配置和解决方案，并在下次需要时递到你的手边。对于追求效能的工程师而言，这种"不重复造轮子"的确定性，比任何黑科技都更加珍贵。

## 资源链接

- GitHub: https://github.com/blader/Claudeception

## 标签

#skills #ClaudeCode #元技能 #经验积累 #自动化 #调试 #开发工具
