# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
# ---
# domain: Z-Microkernel
# layer: gateway
# status: active
# ---
# ---
# domain: Z-Spore
# layer: engine
# status: active
# ---
from __future__ import annotations

import ast
import importlib
import logging
import os
import sqlite3
import time
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.context_compressor import ContextCompressor
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.organs.vector_indexer import VectorIndexer
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

"""
---
Type: Organ
Status: ACTIVE
Version: 4.0.0
Owner: '@Architect'
Authority: organs/D-Execution/AGENTS.md
Layer: L3
Constraint: "[!!] HYBRID_COGNITIVE_RETRIEVAL"
Summary: '认知网关 (Cognitive Gateway) v4.0：支持混合检索（物理拓扑 + 语义向量），实现高精度智力插管。'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cognitive Gateway ≡ Module
# 内涵 ≝ {Cognitive, Gateway}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CognitiveGateway)}
# 功能 ⊢ {Cognitive_Gateway, Init_Cognitive, Validate_Gateway}
# =============================================================================


_log = logging.getLogger(__name__)
_PROJECT_ROOT = os.environ.get("BOS_ROOT", os.getcwd())


def _bootstrap_cognitive_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS cognitive_pools (
            model_id      TEXT PRIMARY KEY,
            synapse_id    TEXT NOT NULL,
            provider_id   TEXT NOT NULL,
            iq_level      REAL NOT NULL,
            cost_per_1k   REAL NOT NULL,
            is_free       INTEGER NOT NULL DEFAULT 0,
            specialties   TEXT NOT NULL,
            quota_remains REAL NOT NULL DEFAULT 1.0,
            status        TEXT NOT NULL DEFAULT 'ONLINE',
            last_update   REAL NOT NULL
        );"""
    )
    conn.commit()


def _load_hub_class():
    global Hub
    try:
        _mod = importlib.import_module("organs.D_Execution.organs.engine.synapse_hub")
        Hub = _mod.Hub
        return _mod.Hub
    except ImportError:
        _log.debug("[CognitiveGateway] SynapseHub not available (D-Execution not installed)")
        return None


class _HubProxy(BaseMembrane):
    def __getattr__(self, name: str):
        return getattr(_load_hub_class(), name)


Hub = _HubProxy()


class CognitiveGateway(BaseMembrane):
    def __init__(self, db_path: str = None) -> None:
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/cognitive_gateway.py")
        self.db_path = db_path or os.environ.get(
            "BOS_COGNITIVE_DB", str(ProjectPaths.get_core_db_path("cognitive.db"))
        )
        self._circuit_breakers = {}  # tool_id -> last_fail_time

        # 初始化检索引擎
        self._compressor = ContextCompressor() if ContextCompressor else None
        self._indexer = VectorIndexer() if VectorIndexer else None

        # 外部信息获取相关
        self._cache = {}  # 外部信息缓存
        self._cache_max_size = 100  # 最大缓存条目数
        self._timeout = 5.0  # 外部请求超时时间（秒）

        self.initialize()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.execute("PRAGMA busy_timeout=30000")
        conn.isolation_level = None  # Set to None to execute PRAGMA
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
        except sqlite3.OperationalError:
            pass  # Ignore if already in other mode
        conn.isolation_level = ""  # Restore autocommit
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def initialize(self) -> None:
        with self._get_connection() as conn:
            _bootstrap_cognitive_schema(conn)

    def call(
        self,
        prompt: str,
        iq_req: float = 5.0,
        spec: str = "general",
        seed_node_ids: list[str] | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """[利维坦真实调用入口] 执行智能调度与上下文注入。

        Args:
            prompt: 原始提示词。
            iq_req: 智力等级需求 (1.0 - 10.0)。
            spec: 专业领域需求。
            seed_node_ids: 可选的初始拓扑节点 ID 列表。
            **kwargs: 其他透传给 Hub 的参数。

        Returns:
            包含执行结果与元数据的字典。
        """
        # 1. 动态套利匹配
        best_node = self._arbitrage_match(iq_req, spec)
        if not best_node:
            return {
                "status": "error",
                "message": "No suitable resource found or all nodes circuit-broken.",
            }

        # 2. 混合上下文智力插管 (Phase 2 Evolution)
        internal_context = self._hybrid_retrieval(prompt, seed_node_ids)

        # 3. 外部信息获取 (Phase 3 Enhancement - ⚠️ 默认关闭以避免性能抖动)
        # external_context = self._external_retrieval(prompt)
        external_context = None

        # 4. 上下文融合
        full_context = self._merge_contexts(internal_context, external_context)
        if full_context:
            prompt = f"{full_context}\n\nUSER_PROMPT: {prompt}"

        tool_id = best_node["synapse_id"].replace("synapse-", "")
        _log.info("🎯 [Arbitrage] 物理链路激活: {tool_id} -> {best_node['model_id']}")

        # 3. 物理委派
        params = {"prompt": prompt, "model": best_node["model_id"]}
        action = "generate" if "ollama" in tool_id else "chat"

        try:
            start_t = time.time()
            res = Hub.call(tool_id, action, params)
            duration = (time.time() - start_t) * 1000

            if res["status"] == "success":
                return {
                    "status": "success",
                    "content": res["data"],
                    "metadata": {
                        "node": best_node["model_id"],
                        "provider": best_node["provider_id"],
                        "duration_ms": duration,
                        "usage": res.get("usage"),  # [Evolution V2] 透传 Usage
                    },
                }
            else:
                self._circuit_breakers[tool_id] = time.time()
                return {"status": "error", "message": f"Synapse {tool_id} execution failed."}
        except (TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            self._circuit_breakers[tool_id] = time.time()
            return {"status": "error", "message": str(e)}

    def _hybrid_retrieval(self, prompt: str, seed_node_ids: list[str] | None = None) -> str | None:
        """执行物理拓扑与语义向量的混合检索。

        Args:
            prompt: 提示词（用于语义向量搜索）。
            seed_node_ids: 初始种子节点列表。

        Returns:
            压缩后的上下文文本或 None。
        """
        if not self._compressor and not self._indexer:
            return None

        all_contexts = []

        # 1. 物理拓扑扩展 (L0 Context)
        if seed_node_ids and self._compressor:
            try:
                topo_ctx = self._compressor.compress(seed_node_ids, depth=1)
                all_contexts.append(topo_ctx)
                _log.info("💉 [Hybrid] 注入拓扑上下文 (Seeds: {len(seed_node_ids)})")
            except (TypeError, ValueError, AttributeError):
                _log.info("⚠️ [Hybrid] 拓扑压缩失败: {e}")

        # 2. 语义向量搜索 (L1 Context)
        if self._indexer:
            try:
                # 针对 prompt 本身进行语义搜索
                search_results = self._indexer.search(prompt, top_k=3)
                if search_results:
                    semantic_seeds = [res[0] for res in search_results]
                    # 将搜索出的节点通过压缩器转化为文本格式
                    if self._compressor:
                        vector_ctx = self._compressor.compress(semantic_seeds, depth=0)
                        all_contexts.append(vector_ctx)
                        _log.info("💉 [Hybrid] 注入语义上下文 (Top-K: {len(semantic_seeds)})")
            except (TypeError, ValueError, AttributeError):
                _log.info("⚠️ [Hybrid] 向量检索失败: {e}")

        if not all_contexts:
            return None

        normalized_contexts = [
            "\n".join(chunk) if isinstance(chunk, list) else str(chunk)
            for chunk in all_contexts
            if chunk
        ]
        return "\n\n".join(normalized_contexts)

    def _external_retrieval(self, prompt: str, use_cache: bool = True) -> str | None:
        """外部信息获取 - 从文档、代码库、API 获取外部信息。

        Args:
            prompt: 原始提示词。
            use_cache: 是否允许使用缓存。

        Returns:
            融合后的外部上下文或 None。
        """
        import hashlib

        # 1. 检查缓存
        cache_key = hashlib.md5(prompt.encode()).hexdigest()
        if use_cache and cache_key in self._cache:
            cached = self._cache[cache_key]
            # 检查缓存是否过期（10分钟）
            if time.time() - cached["timestamp"] < 600:
                _log.info("💾 [External] 缓存命中: {cache_key[:8]}...")
                return cached["content"]
            else:
                # 删除过期缓存
                del self._cache[cache_key]

        all_contexts = []

        # 2. 文档检索
        doc_ctx = self._retrieve_from_document(prompt)
        if doc_ctx:
            all_contexts.append(doc_ctx)
            _log.info("📄 [External] 注入文档上下文")

        # 3. 代码检索
        code_ctx = self._retrieve_from_code(prompt)
        if code_ctx:
            all_contexts.append(code_ctx)
            _log.info("💻 [External] 注入代码上下文")

        # 4. API 检索
        api_ctx = self._call_external_api(prompt)
        if api_ctx:
            all_contexts.append(api_ctx)
            _log.info("🌐 [External] 注入 API 上下文")

        if not all_contexts:
            return None

        result = "\n\n".join(all_contexts)

        # 3. 更新缓存
        if use_cache:
            self._cache[cache_key] = {"content": result, "timestamp": time.time()}
            # 限制缓存大小
            if len(self._cache) > self._cache_max_size:
                # 删除最旧的 50% 缓存条目
                sorted_items = sorted(self._cache.items(), key=lambda x: x[1]["timestamp"])
                for key, _ in sorted_items[: self._cache_max_size // 2]:
                    del self._cache[key]

        return result

    def _merge_contexts(self, internal_ctx: str | None, external_ctx: str | None) -> str | None:
        """融合内部和外部上下文。

        Args:
            internal_ctx: 内部检索到的上下文。
            external_ctx: 外部检索到的上下文。

        Returns:
            合并后的文本。
        """
        contexts = []

        if internal_ctx:
            contexts.append("# Internal Context\n" + internal_ctx)

        if external_ctx:
            contexts.append("# External Context\n" + external_ctx)

        return "\n\n".join(contexts) if contexts else None

    def _extract_document_references(self, prompt: str) -> list[str]:
        """从 prompt 中提取文档引用"""
        import re

        # 匹配 docs/*.md 或类似的文档路径
        pattern = r"(?:docs/|documentation/)?(?:[\w-]+/)*[\w-]+\.md"
        matches = re.findall(pattern, prompt)
        return matches

    def _retrieve_from_document(self, prompt: str) -> str | None:
        """从文档中检索相关信息"""
        try:
            refs = self._extract_document_references(prompt)
            if not refs:
                return None

            # 查找第一个存在的文档
            for ref in refs:
                doc_path = os.path.join(_PROJECT_ROOT, ref)
                if os.path.exists(doc_path):
                    with open(doc_path, encoding="utf-8") as f:
                        content = f.read()

                    # 简单提取：返回前 2000 个字符（实际应该根据 prompt 进行智能提取）
                    summary = content[:2000]
                    if len(content) > 2000:
                        summary += "\n... (内容截断)"

                    return f"Document: {ref}\n\n{summary}"

            return None
        except OSError:
            _log.info("⚠️ [External] 文档检索失败: {e}")
            return None

    def _extract_code_references(self, prompt: str) -> list[str]:
        """从 prompt 中提取代码引用（函数名、类名）"""
        import re

        # 匹配类名或函数名
        pattern = r"\b(?:class|def|function)\s+([a-zA-Z0-9_]+)\b"
        matches = re.findall(pattern, prompt)
        return matches

    def _retrieve_from_code(self, prompt: str) -> str | None:
        """从代码库中检索相关信息。"""
        symbols = self._extract_code_references(prompt)
        _log.debug("DEBUG symbols found: %s", symbols)
        if not symbols:
            return None

        results = []
        # 扫描核心目录
        search_paths = [
            os.path.join(_PROJECT_ROOT, "nucleus"),
            os.path.join(_PROJECT_ROOT, "organs"),
        ]

        for symbol in symbols:
            found_snippet = self._find_symbol_in_paths(symbol, search_paths)
            if found_snippet:
                results.append(found_snippet)

        return "\n\n".join(results) if results else None

    def _find_symbol_in_paths(self, symbol: str, paths: list[str]) -> str | None:
        for root_path in paths:
            if not os.path.exists(root_path):
                continue
            for root, _, files in os.walk(root_path):
                for file in files:
                    if file.endswith(".py"):
                        path = os.path.join(root, file)
                        try:
                            with open(path, encoding="utf-8") as f:
                                code = f.read()
                            if symbol in code:
                                _log.debug("DEBUG symbol %s found in %s", symbol, path)
                                snippet = self._extract_symbol_snippet(code, symbol, path)
                                if snippet:
                                    return snippet
                        except OSError:
                            continue
        return None

    def _extract_symbol_snippet(self, code: str, symbol: str, filepath: str) -> str | None:
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if node.name == symbol:
                        # 获取代码行
                        lines = code.splitlines()
                        start = node.lineno - 1

                        # [Evolution V4] 尝试获取精确的结束行 (Python 3.8+)
                        if hasattr(node, "end_lineno") and node.end_lineno:
                            end = node.end_lineno
                        else:
                            # 回退到简单的前 20 行
                            end = min(len(lines), start + 20)

                        # 限制最大长度，防止单次注入过大
                        if end - start > 100:
                            end = start + 100
                            suffix = "\n... (代码过长，已截断)"
                        else:
                            suffix = ""

                        snippet = "\n".join(lines[start:end]) + suffix
                        rel_path = os.path.relpath(filepath, _PROJECT_ROOT)
                        return f"Code Symbol: {symbol} (in {rel_path})\n```python\n{snippet}\n```"
        except (OSError, AttributeError, IndexError, ValueError, SyntaxError):
            # AST 解析失败通常是因为语法不兼容或非 Python 文件
            pass
        return None

    def _extract_api_references(self, prompt: str) -> dict | None:
        """从 prompt 中提取 API 调用需求"""
        # 检测 GitHub API、NPM API、PyPI API 等关键词
        if any(keyword in prompt.lower() for keyword in ["github", "repo", "repository"]):
            return {"type": "github", "target": "repository"}
        elif any(keyword in prompt.lower() for keyword in ["npm", "package"]):
            return {"type": "npm", "target": "package"}
        elif any(keyword in prompt.lower() for keyword in ["pypi", "python package"]):
            return {"type": "pypi", "target": "package"}
        return None

    def _call_external_api(self, prompt: str) -> str | None:
        """调用外部 API 获取信息"""
        try:
            api_ref = self._extract_api_references(prompt)
            if not api_ref:
                return None

            # 简单实现：返回 API 类型的说明
            # 实际应该调用真实的 API
            if api_ref["type"] == "github":
                return "GitHub API: 检测到 GitHub 相关请求（需要实现真实 API 调用）"
            elif api_ref["type"] == "npm":
                return "NPM API: 检测到 NPM 包相关请求（需要实现真实 API 调用）"
            elif api_ref["type"] == "pypi":
                return "PyPI API: 检测到 Python 包相关请求（需要实现真实 API 调用）"

            return None
        except (TypeError, ValueError, AttributeError):
            _log.info("⚠️ [External] API 调用失败: {e}")
            return None

    def _arbitrage_match(self, iq_req: float, spec: str) -> dict | None:
        candidates = []
        now = time.time()
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM cognitive_pools WHERE status='ONLINE'").fetchall()
            for row in rows:
                n = dict(row)
                tool_id = n["synapse_id"].replace("synapse-", "")

                if tool_id in self._circuit_breakers:
                    if now - self._circuit_breakers[tool_id] < 60:
                        continue

                if n["iq_level"] < iq_req:
                    continue

                is_local = 1 if "ollama" in tool_id else 0
                score = (
                    (min(n["iq_level"] / iq_req, 1.0) * 50)
                    + (40 if n["is_free"] else 0)
                    + (20 if is_local else 0)
                )
                candidates.append((score, n))

        if not candidates:
            return None
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]

    def validate_internal_state(self) -> bool:
        return True


Gateway = CognitiveGateway()
