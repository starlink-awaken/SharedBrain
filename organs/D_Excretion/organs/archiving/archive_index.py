from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] RESOURCE_CLEANUP'
Summary: ArchiveIndex — full-text and metadata indexing for fast archive retrieval
Tags:
- index
- search
- archive
- excretion
Authority: organs/D-Excretion/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Archive Index ≡ SearchEngine
# 内涵 ≝ {Archive, Index, SearchEngine}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, ArchiveIndex)}
# 功能 ⊢ {Archive_Index, Init_Index, Validate_Engine}
# =============================================================================
import json
import logging
import re
import sqlite3
import threading
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        def call(self, *a: object, **kw: object) -> dict[str, object]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


_log = logging.getLogger(__name__)

DEFAULT_DB_PATH = ProjectPaths.get_db_path("excretion", "archive_index.db")


class IndexType(Enum):
    """索引类型枚举。"""

    FULLTEXT = "fulltext"
    METADATA = "metadata"
    TAG = "tag"
    TEMPORAL = "temporal"


@dataclass
class IndexDocument:
    """索引文档表示。"""

    doc_id: str
    content: str
    title: str = ""
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    archived_at: float | None = None
    domain: str = ""
    content_type: str = "text/plain"
    size_bytes: int = 0
    checksum: str = ""
    language: str = "en"


@dataclass
class SearchResult:
    """搜索结果表示。"""

    doc_id: str
    title: str
    content_snippet: str
    score: float
    tags: list[str]
    metadata: dict[str, Any]
    created_at: float
    domain: str


class Tokenizer:
    """文本分词器。"""

    # 简单的英文分词模式
    WORD_PATTERN = re.compile(r"\b\w+\b", re.UNICODE)
    # 中文分词简单模式（按字符）
    CHINESE_PATTERN = re.compile(r"[\u4e00-\u9fff]+", re.UNICODE)

    @staticmethod
    def tokenize(text: str, language: str = "en") -> list[str]:
        """将文本分词为标记列表。"""
        tokens = []

        if language in ["zh", "zh-cn", "zh-tw"]:
            # 中文按字符分词
            chinese_matches = Tokenizer.CHINESE_PATTERN.findall(text)
            tokens.extend(chinese_matches)
            # 也提取英文单词
            tokens.extend(Tokenizer.WORD_PATTERN.findall(text))
        else:
            # 英文等语言按单词分词
            tokens.extend(Tokenizer.WORD_PATTERN.findall(text))

        # 转小写并去重
        return list({t.lower() for t in tokens if len(t) > 1})

    @staticmethod
    def extract_ngrams(tokens: list[str], n: int = 2) -> list[str]:
        """提取n-gram用于短语搜索。"""
        ngrams = []
        for i in range(len(tokens) - n + 1):
            ngrams.append(" ".join(tokens[i : i + n]))
        return ngrams


class InvertedIndex:
    """内存倒排索引结构。"""

    def __init__(self) -> None:
        self._index: dict[str, set[str]] = {}
        self._document_lengths: dict[str, int] = {}
        self._avg_document_length: float = 0.0
        self._total_docs: int = 0
        self._lock = threading.RLock()

    def add_document(self, doc_id: str, tokens: list[str]) -> None:
        """添加文档到索引。"""
        with self._lock:
            # 存储词项到文档的映射
            for token in set(tokens):
                if token not in self._index:
                    self._index[token] = set()
                self._index[token].add(doc_id)

            # 存储文档长度
            self._document_lengths[doc_id] = len(tokens)
            self._total_docs += 1
            self._update_avg_length()

    def remove_document(self, doc_id: str) -> None:
        """从索引中移除文档。"""
        with self._lock:
            # 从所有词项的 postings 中移除
            for token, postings in list(self._index.items()):
                postings.discard(doc_id)
                if not postings:
                    del self._index[token]

            # 移除文档长度
            self._document_lengths.pop(doc_id, None)
            self._total_docs = max(0, self._total_docs - 1)
            self._update_avg_length()

    def _update_avg_length(self) -> None:
        """更新平均文档长度。"""
        if self._document_lengths:
            self._avg_document_length = sum(self._document_lengths.values()) / len(
                self._document_lengths
            )
        else:
            self._avg_document_length = 0.0

    def search(self, query_tokens: list[str], limit: int = 10) -> dict[str, float]:
        """使用BM25算法搜索文档。"""
        k1 = 1.5  # 词频饱和参数
        b = 0.75  # 长度归一化参数

        with self._lock:
            scores: dict[str, float] = {}

            for token in query_tokens:
                if token not in self._index:
                    continue

                # 计算 IDF
                df = len(self._index[token])
                idf = max(0, ((self._total_docs - df + 0.5) / (df + 0.5)))

                # 计算每个文档的分数
                for doc_id in self._index[token]:
                    doc_length = self._document_lengths.get(doc_id, 0)

                    # 简化的 TF（词频）
                    tf = 1.0  # 布尔 TF

                    # BM25 分数
                    numerator = tf * (k1 + 1)
                    denominator = tf + k1 * (
                        1 - b + b * (doc_length / (self._avg_document_length or 1))
                    )
                    score = idf * (numerator / denominator)

                    scores[doc_id] = scores.get(doc_id, 0) + score

            # 按分数排序
            return dict(sorted(scores.items(), key=lambda x: x[1], reverse=True)[:limit])

    def get_stats(self) -> dict[str, Any]:
        """获取索引统计信息。"""
        with self._lock:
            return {
                "total_tokens": len(self._index),
                "total_documents": self._total_docs,
                "avg_document_length": self._avg_document_length,
            }


class ArchiveIndex(BaseMembrane):
    """归档数据索引 - 提供全文检索和元数据索引。

    支持全文搜索、元数据过滤、标签搜索和时间范围查询，
    使用倒排索引和SQLite FTS5实现快速检索。
    """

    def __init__(self, db_path: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/archive_index.py")
        self.db_path = db_path or DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

        self._inverted_index = InvertedIndex()
        self._tokenizer = Tokenizer()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def _init_db(self) -> None:
        with self._connect() as conn:
            # 文档表
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    doc_id      TEXT PRIMARY KEY,
                    content     TEXT NOT NULL,
                    title       TEXT DEFAULT '',
                    tags        TEXT DEFAULT '[]',
                    metadata    TEXT DEFAULT '{}',
                    created_at  REAL NOT NULL,
                    updated_at  REAL NOT NULL,
                    archived_at REAL,
                    domain      TEXT DEFAULT '',
                    content_type TEXT DEFAULT 'text/plain',
                    size_bytes  INTEGER DEFAULT 0,
                    checksum    TEXT DEFAULT '',
                    language    TEXT DEFAULT 'en'
                )
                """
            )

            # FTS5 全文搜索表
            conn.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(
                    doc_id UNINDEXED,
                    content,
                    title,
                    tags,
                    content='documents',
                    content_rowid='rowid'
                )
                """
            )

            # 元数据索引表
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS metadata_index (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    doc_id      TEXT NOT NULL,
                    key         TEXT NOT NULL,
                    value       TEXT,
                    value_type  TEXT DEFAULT 'string',
                    FOREIGN KEY (doc_id) REFERENCES documents(doc_id) ON DELETE CASCADE
                )
                """
            )

            # 标签索引表
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tag_index (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    doc_id      TEXT NOT NULL,
                    tag         TEXT NOT NULL COLLATE NOCASE,
                    FOREIGN KEY (doc_id) REFERENCES documents(doc_id) ON DELETE CASCADE
                )
                """
            )

            # 时间范围索引
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS temporal_index (
                    doc_id      TEXT PRIMARY KEY,
                    created_at  REAL NOT NULL,
                    updated_at  REAL NOT NULL,
                    archived_at REAL,
                    year        INTEGER,
                    month       INTEGER,
                    day         INTEGER,
                    FOREIGN KEY (doc_id) REFERENCES documents(doc_id) ON DELETE CASCADE
                )
                """
            )

            # 索引
            conn.execute("CREATE INDEX IF NOT EXISTS idx_metadata_key ON metadata_index(key)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_metadata_value ON metadata_index(value)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_tag_name ON tag_index(tag)")
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_temporal_created ON temporal_index(created_at)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_temporal_archived ON temporal_index(archived_at)"
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_documents_domain ON documents(domain)")

            conn.commit()

    def _sync_fts(self, doc_id: str) -> None:
        """同步FTS表。"""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT rowid, content, title, tags FROM documents WHERE doc_id = ?", (doc_id,)
            ).fetchone()
            if row:
                conn.execute(
                    "INSERT OR REPLACE INTO documents_fts(rowid, doc_id, content, title, tags) VALUES (?, ?, ?, ?, ?)",
                    (row["rowid"], doc_id, row["content"], row["title"], row["tags"]),
                )
                conn.commit()

    # ------------------------------------------------------------------
    # Public API - Indexing
    # ------------------------------------------------------------------

    def index_document(self, document: IndexDocument) -> bool:
        """索引文档。"""
        now = time.time()

        try:
            with self._connect() as conn:
                # 插入或更新文档
                conn.execute(
                    """
                    INSERT OR REPLACE INTO documents
                        (doc_id, content, title, tags, metadata, created_at, updated_at,
                         archived_at, domain, content_type, size_bytes, checksum, language)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        document.doc_id,
                        document.content,
                        document.title,
                        json.dumps(document.tags),
                        json.dumps(document.metadata),
                        document.created_at,
                        now,
                        document.archived_at,
                        document.domain,
                        document.content_type,
                        document.size_bytes,
                        document.checksum,
                        document.language,
                    ),
                )

                # 更新FTS
                self._sync_fts(document.doc_id)

                # 更新元数据索引
                conn.execute("DELETE FROM metadata_index WHERE doc_id = ?", (document.doc_id,))
                for key, value in document.metadata.items():
                    conn.execute(
                        "INSERT INTO metadata_index (doc_id, key, value, value_type) VALUES (?, ?, ?, ?)",
                        (document.doc_id, key, str(value), type(value).__name__),
                    )

                # 更新标签索引
                conn.execute("DELETE FROM tag_index WHERE doc_id = ?", (document.doc_id,))
                for tag in document.tags:
                    conn.execute(
                        "INSERT INTO tag_index (doc_id, tag) VALUES (?, ?)", (document.doc_id, tag)
                    )

                # 更新时间索引
                created_dt = datetime.fromtimestamp(document.created_at, UTC)
                conn.execute(
                    """
                    INSERT OR REPLACE INTO temporal_index
                        (doc_id, created_at, updated_at, archived_at, year, month, day)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        document.doc_id,
                        document.created_at,
                        now,
                        document.archived_at,
                        created_dt.year,
                        created_dt.month,
                        created_dt.day,
                    ),
                )

                conn.commit()

            # 更新倒排索引
            tokens = self._tokenizer.tokenize(
                document.content + " " + document.title, document.language
            )
            self._inverted_index.add_document(document.doc_id, tokens)

            _log.debug("Indexed document: %s", document.doc_id)
            return True

        except (sqlite3.Error, json.JSONDecodeError, ValueError, TypeError) as e:
            _log.error("Failed to index document %s: %s", document.doc_id, e)
            return False

    def remove_document(self, doc_id: str) -> bool:
        """从索引中移除文档。"""
        try:
            with self._connect() as conn:
                conn.execute("DELETE FROM documents WHERE doc_id = ?", (doc_id,))
                conn.execute("DELETE FROM documents_fts WHERE doc_id = ?", (doc_id,))
                conn.execute("DELETE FROM metadata_index WHERE doc_id = ?", (doc_id,))
                conn.execute("DELETE FROM tag_index WHERE doc_id = ?", (doc_id,))
                conn.execute("DELETE FROM temporal_index WHERE doc_id = ?", (doc_id,))
                conn.commit()

            self._inverted_index.remove_document(doc_id)
            _log.debug("Removed document from index: %s", doc_id)
            return True

        except sqlite3.Error as e:
            _log.error("Failed to remove document %s: %s", doc_id, e)
            return False

    def get_document(self, doc_id: str) -> IndexDocument | None:
        """从索引获取文档。"""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM documents WHERE doc_id = ?", (doc_id,)).fetchone()
        if row:
            return IndexDocument(
                doc_id=row["doc_id"],
                content=row["content"],
                title=row["title"],
                tags=json.loads(row["tags"]) if row["tags"] else [],
                metadata=json.loads(row["metadata"]) if row["metadata"] else {},
                created_at=row["created_at"],
                updated_at=row["updated_at"],
                archived_at=row["archived_at"],
                domain=row["domain"],
                content_type=row["content_type"],
                size_bytes=row["size_bytes"],
                checksum=row["checksum"],
                language=row["language"],
            )
        return None

    # ------------------------------------------------------------------
    # Public API - Search
    # ------------------------------------------------------------------

    def search_fulltext(
        self,
        query: str,
        limit: int = 10,
        offset: int = 0,
        domain: str | None = None,
    ) -> list[SearchResult]:
        """全文搜索。"""
        results = []

        try:
            with self._connect() as conn:
                sql = "SELECT doc_id, title, snippet(documents_fts, 2, '<mark>', '</mark>', '...', 30) AS snippet FROM documents_fts WHERE documents_fts MATCH ?"
                params = [query]

                if domain:
                    sql += " AND doc_id IN (SELECT doc_id FROM documents WHERE domain = ?)"
                    params.append(domain)

                sql += " ORDER BY rank LIMIT ? OFFSET ?"
                params.extend([limit, offset])

                rows = conn.execute(sql, params).fetchall()

                for row in rows:
                    doc = self.get_document(row["doc_id"])
                    if doc:
                        results.append(
                            SearchResult(
                                doc_id=row["doc_id"],
                                title=row["title"],
                                content_snippet=row["snippet"],
                                score=0.0,
                                tags=doc.tags,
                                metadata=doc.metadata,
                                created_at=doc.created_at,
                                domain=doc.domain,
                            )
                        )

        except sqlite3.Error as e:
            _log.error("Full-text search error: %s", e)

        return results

    def search_metadata(
        self,
        filters: dict[str, Any],
        limit: int = 10,
    ) -> list[SearchResult]:
        """元数据搜索。"""
        results = []

        try:
            with self._connect() as conn:
                sql = "SELECT DISTINCT d.doc_id, d.title, d.content, d.tags, d.metadata, d.created_at, d.domain FROM documents d"
                where_clauses = []
                params = []

                for key, value in filters.items():
                    where_clauses.append(
                        "d.doc_id IN (SELECT doc_id FROM metadata_index WHERE key = ? AND value = ?)"
                    )
                    params.extend([key, str(value)])

                if where_clauses:
                    sql += " WHERE " + " AND ".join(where_clauses)

                sql += f" LIMIT {limit}"

                rows = conn.execute(sql, params).fetchall()

                for row in rows:
                    results.append(
                        SearchResult(
                            doc_id=row["doc_id"],
                            title=row["title"],
                            content_snippet=row["content"][:200] + "...",
                            score=0.0,
                            tags=json.loads(row["tags"]) if row["tags"] else [],
                            metadata=json.loads(row["metadata"]) if row["metadata"] else {},
                            created_at=row["created_at"],
                            domain=row["domain"],
                        )
                    )

        except (sqlite3.Error, json.JSONDecodeError) as e:
            _log.error("Metadata search error: %s", e)

        return results

    def search_tags(self, tags: list[str], operator: str = "OR") -> list[str]:
        """标签搜索，返回匹配的文档ID列表。"""
        if not tags:
            return []

        try:
            with self._connect() as conn:
                placeholders = ",".join("?" * len(tags))
                if operator.upper() == "AND":
                    # 所有标签都必须匹配
                    sql = f"""
                        SELECT doc_id FROM tag_index
                        WHERE tag IN ({placeholders})
                        GROUP BY doc_id
                        HAVING COUNT(DISTINCT tag) = ?
                    """
                    rows = conn.execute(sql, tags + [len(tags)]).fetchall()
                else:
                    # 任一标签匹配即可
                    sql = f"SELECT DISTINCT doc_id FROM tag_index WHERE tag IN ({placeholders})"
                    rows = conn.execute(sql, tags).fetchall()

                return [row["doc_id"] for row in rows]

        except sqlite3.Error as e:
            _log.error("Tag search error: %s", e)
            return []

    def search_temporal(
        self,
        start_time: float | None = None,
        end_time: float | None = None,
        field: str = "created_at",
        limit: int = 10,
    ) -> list[SearchResult]:
        """时间范围搜索。"""
        results = []

        try:
            with self._connect() as conn:
                sql = "SELECT d.doc_id, d.title, d.content, d.tags, d.metadata, d.created_at, d.domain FROM documents d"
                where_clauses = []
                params = []

                if start_time is not None:
                    where_clauses.append(f"d.{field} >= ?")
                    params.append(start_time)

                if end_time is not None:
                    where_clauses.append(f"d.{field} <= ?")
                    params.append(end_time)

                if where_clauses:
                    sql += " WHERE " + " AND ".join(where_clauses)

                sql += f" ORDER BY d.{field} DESC LIMIT {limit}"

                rows = conn.execute(sql, params).fetchall()

                for row in rows:
                    results.append(
                        SearchResult(
                            doc_id=row["doc_id"],
                            title=row["title"],
                            content_snippet=row["content"][:200] + "...",
                            score=0.0,
                            tags=json.loads(row["tags"]) if row["tags"] else [],
                            metadata=json.loads(row["metadata"]) if row["metadata"] else {},
                            created_at=row["created_at"],
                            domain=row["domain"],
                        )
                    )

        except (sqlite3.Error, json.JSONDecodeError) as e:
            _log.error("Temporal search error: %s", e)

        return results

    # ------------------------------------------------------------------
    # Public API - Management
    # ------------------------------------------------------------------

    def get_index_stats(self) -> dict[str, Any]:
        """获取索引统计信息。"""
        with self._connect() as conn:
            doc_count = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
            tag_count = conn.execute("SELECT COUNT(DISTINCT tag) FROM tag_index").fetchone()[0]
            total_size = conn.execute("SELECT SUM(size_bytes) FROM documents").fetchone()[0] or 0

        return {
            "total_documents": doc_count,
            "unique_tags": tag_count,
            "total_size_bytes": total_size,
            "inverted_index": self._inverted_index.get_stats(),
        }

    def optimize_index(self) -> None:
        """优化索引（重建FTS表）。"""
        with self._connect() as conn:
            conn.execute("INSERT INTO documents_fts(documents_fts) VALUES('optimize')")
            conn.commit()
        _log.info("Archive index optimized")

    def validate_internal_state(self) -> bool:
        """验证内部状态。"""
        return self.db_path.exists()
