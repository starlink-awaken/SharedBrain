---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Rust 学习笔记

## 所有权 (Ownership)
- 每个值有且只有一个所有者
- 所有权可以转移（move），不能复制
- 引用（&T）和可变引用（&mut T）

## 借用检查器 (Borrow Checker)
- 编译时保证内存安全
- 生命周期参数 'a 标注引用有效期

# Go 并发编程

## Goroutine
```go
go func() {
    fmt.Println("hello")
}()
```

## Channel
- 无缓冲 channel 同步通信
- 有缓冲 channel 异步通信
- select 多路复用

# Python 数据处理 2026-Q1 总结

## 掌握的库
- pandas: 数据处理基础
- numpy: 数值计算
- matplotlib: 数据可视化

## 下一步计划
- 学习 PyTorch 深度学习
- 完成数据工程 pipeline 搭建
- 研究 LLM prompt engineering

# 分布式系统学习

## Raft 协议
- Leader Election
- Log Replication
- Safety
