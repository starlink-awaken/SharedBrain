# ---
# domain: workflows
# layer: tool
# status: active
# ---
# scripts/personal_ingest/__init__.py
"""Personal Knowledge Ingestion Pipeline — 个人知识采集管道。

模块:
    parse_wechat      微信聊天导出解析
    parse_notes       Markdown 笔记解析
    parse_bookmarks   浏览器书签解析
    ingest_to_factgraph  JSON-LD → FactGraph 写入
    run_pipeline      管道编排 + HITL Checkpoint
"""
