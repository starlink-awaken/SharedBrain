"""
---
Type: Plugin
Status: ACTIVE
Version: 0.1.0
Owner: "@Builder"
Layer: plugins/examples
Summary: File Reader Plugin — search and read local files safely.
Tags:
  - filesystem
  - utility
  - m11
Authority: nucleus/Z-Core/L2-Law/plugin-spec.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# FileReaderPlugin ≡ Module
# 内涵 ≝ {FileReaderPlugin, METADATA}
# 外延 ≝ {e | e ∈ Plugins ∧ implements(e, SynapsePlugin)}
# 功能 ⊢ {Read_File, Search_Files}
# =============================================================================


from pathlib import Path

from nucleus.interfaces.plugin_interface import PluginMetadata, SynapsePlugin

METADATA = PluginMetadata(
    name="file-reader",
    version="0.1.0",
    description="Read and search local files safely",
    author="B-OS Core Team",
    capabilities=["read_file", "search_files"],
    eu_cost_per_call=0.5,
    requires_network=False,
)


class FileReaderPlugin(SynapsePlugin):
    """Plugin that reads and searches local files within allowed paths."""

    ALLOWED_EXTENSIONS = {".txt", ".md", ".json", ".yaml", ".yml", ".toml", ".py", ".csv"}

    def __init__(self) -> None:
        self._initialized: bool = False
        self._config: dict = {}
        self._base_path: Path = Path(".").resolve()

    # ------------------------------------------------------------------
    # SynapsePlugin ABC compliance
    # ------------------------------------------------------------------

    @property
    def metadata(self) -> PluginMetadata:
        return METADATA

    async def init(self, config: dict) -> None:
        """Async init — delegates to sync initialize() for ABC compliance."""
        self.initialize(config)

    async def cleanup(self) -> None:
        """Async cleanup — delegates to teardown()."""
        self.teardown()

    # ------------------------------------------------------------------
    # Public synchronous API (used by tests and CLI)
    # ------------------------------------------------------------------

    def initialize(self, config: dict | None = None) -> None:
        """Initialize plugin with optional config dict."""
        self._config = config or {}
        self._base_path = Path(self._config.get("base_path", ".")).resolve()
        self._initialized = True

    def execute(self, action: str, params: dict | None = None) -> dict:  # type: ignore[override]
        """Execute a synchronous action. Supported: read_file, search_files."""
        if not self._initialized:
            raise RuntimeError("Plugin not initialized — call initialize() first")
        return self._dispatch(action, params or {})

    def teardown(self) -> None:
        """Reset plugin state."""
        self._initialized = False

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _dispatch(self, action: str, params: dict) -> dict:
        if action == "read_file":
            return self._read_file(params.get("path", ""))
        if action == "search_files":
            return self._search_files(
                params.get("query", ""),
                params.get("directory", "."),
                params.get("extensions", None),
            )
        raise ValueError(f"Unknown action: {action!r}. Supported: read_file, search_files")

    def _read_file(self, path_str: str) -> dict:
        path = self._resolve_path(path_str)
        if not path.exists():
            return {"success": False, "error": f"File not found: {path_str}"}
        if path.suffix not in self.ALLOWED_EXTENSIONS:
            return {"success": False, "error": f"File type {path.suffix} not allowed"}
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
            return {
                "success": True,
                "path": str(path),
                "content": content[:10_000],  # max 10k chars
                "size_bytes": path.stat().st_size,
                "truncated": len(content) > 10_000,
            }
        except (PermissionError, OSError) as e:
            return {"success": False, "error": str(e)}

    def _search_files(
        self,
        query: str,
        directory: str,
        extensions: list[str] | None,
    ) -> dict:
        exts = (
            {f".{e.lstrip('.')}" for e in extensions}
            if extensions
            else self.ALLOWED_EXTENSIONS
        )
        base = self._resolve_path(directory)
        if not base.is_dir():
            return {"success": False, "error": f"Directory not found: {directory}"}
        matches: list[dict] = []
        try:
            for f in base.rglob("*"):
                if not f.is_file() or f.suffix not in exts:
                    continue
                if len(matches) >= 50:  # limit results
                    break
                if query.lower() in f.name.lower() or (
                    query and self._file_contains(f, query)
                ):
                    matches.append(
                        {"path": str(f), "name": f.name, "size_bytes": f.stat().st_size}
                    )
        except PermissionError:
            pass
        return {"success": True, "matches": matches, "count": len(matches), "query": query}

    def _resolve_path(self, path_str: str) -> Path:
        p = Path(path_str)
        if not p.is_absolute():
            p = self._base_path / p
        return p.resolve()

    def _file_contains(self, path: Path, query: str) -> bool:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")[:5000]
            return query.lower() in text.lower()
        except Exception:  # noqa: BLE001
            return False


plugin_class = FileReaderPlugin
