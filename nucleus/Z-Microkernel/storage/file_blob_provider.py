from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# File Blob Provider ≡ Module
# 内涵 ≝ {File, Blob, Provider}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FileBlobProvider)}
# 功能 ⊢ {File_Blob, Blob_Provider, Provider_Init}
# =============================================================================

"""
File-based Blob Storage Provider.

Provides a filesystem-based implementation of the IBlobProvider interface
for storing binary large objects as files.

---
Type: Module
Status: ACTIVE
Layer: L1
Authority: conductor/tracks/next_phase_technical_plan_20260317/TECHNICAL_PLAN.md
---
"""


import hashlib
import json
import logging
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

from .interfaces import IBlobProvider

_log = logging.getLogger(__name__)


class FileBlobProvider(IBlobProvider):
    """File-based blob storage provider.

    Implements the IBlobProvider interface using the local filesystem.
    Blobs are stored as individual files with accompanying metadata files.

    Features:
    - Content-addressable storage (SHA-256 based identifiers)
    - Metadata tracking (size, content type, timestamps)
    - Support for large files (>100MB)
    - Prefix-based blob listing

    Directory structure:
        root_dir/
            blobs/
                {first_2_chars}/
                    {blob_id}
            meta/
                {blob_id}.json

    Example:
        provider = FileBlobProvider(Path("/data/blobs"))
        blob_id = provider.upload(Path("document.pdf"), file_data)
        metadata = provider.get_metadata(blob_id)
    """

    def __init__(self, root_dir: Path, auto_init: bool = True) -> None:
        """Initialize file blob provider.

        Args:
            root_dir: Root directory for blob storage
            auto_init: If True, automatically create directory structure
        """
        self._root_dir = root_dir
        self._blobs_dir = root_dir / "blobs"
        self._meta_dir = root_dir / "meta"

        if auto_init:
            self._blobs_dir.mkdir(parents=True, exist_ok=True)
            self._meta_dir.mkdir(parents=True, exist_ok=True)

        _log.info(f"[FileBlobProvider] Initialized: {root_dir}")

    def _compute_id(self, data: bytes) -> str:
        """Compute SHA-256 based identifier for blob data."""
        return hashlib.sha256(data).hexdigest()

    def _get_blob_path(self, identifier: str) -> Path:
        """Get filesystem path for a blob identifier."""
        # Use first 2 chars as subdirectory for filesystem performance
        subdir = identifier[:2]
        return self._blobs_dir / subdir / identifier

    def _get_meta_path(self, identifier: str) -> Path:
        """Get filesystem path for blob metadata."""
        return self._meta_dir / f"{identifier}.json"

    def _read_metadata(self, identifier: str) -> dict:
        """Read metadata for a blob."""
        meta_path = self._get_meta_path(identifier)
        if not meta_path.exists():
            return {}

        try:
            return json.loads(meta_path.read_text())
        except (json.JSONDecodeError, OSError):
            return {}

    def _write_metadata(self, identifier: str, metadata: dict) -> None:
        """Write metadata for a blob."""
        meta_path = self._get_meta_path(identifier)
        meta_path.parent.mkdir(parents=True, exist_ok=True)
        meta_path.write_text(json.dumps(metadata, indent=2))

    # =========================================================================
    # IBlobProvider interface
    # =========================================================================

    def upload(self, path: Path, data: bytes) -> str:
        """Upload blob data and return identifier."""
        identifier = self._compute_id(data)
        blob_path = self._get_blob_path(identifier)

        # Check if already exists (deduplication)
        if blob_path.exists():
            _log.debug(f"[FileBlobProvider] Blob already exists: {identifier}")
            # Update access time in metadata
            meta = self._read_metadata(identifier)
            meta["last_accessed"] = datetime.now().isoformat()
            meta["access_count"] = meta.get("access_count", 0) + 1
            self._write_metadata(identifier, meta)
            return identifier

        # Ensure subdirectory exists
        blob_path.parent.mkdir(parents=True, exist_ok=True)

        # Write blob data
        blob_path.write_bytes(data)

        # Write metadata
        metadata = {
            "identifier": identifier,
            "logical_path": str(path),
            "size_bytes": len(data),
            "content_type": self._guess_content_type(path),
            "created_at": datetime.now().isoformat(),
            "last_accessed": datetime.now().isoformat(),
            "access_count": 1,
            "checksum_sha256": identifier,
        }
        self._write_metadata(identifier, metadata)

        _log.info(f"[FileBlobProvider] Uploaded blob: {identifier} ({len(data)} bytes)")
        return identifier

    def download(self, identifier: str) -> bytes:
        """Download blob by identifier."""
        blob_path = self._get_blob_path(identifier)

        if not blob_path.exists():
            raise KeyError(f"Blob not found: {identifier}")

        # Update access metadata
        meta = self._read_metadata(identifier)
        meta["last_accessed"] = datetime.now().isoformat()
        meta["access_count"] = meta.get("access_count", 0) + 1
        self._write_metadata(identifier, meta)

        return blob_path.read_bytes()

    def get_metadata(self, identifier: str) -> dict:
        """Get blob metadata without downloading content."""
        blob_path = self._get_blob_path(identifier)

        if not blob_path.exists():
            raise KeyError(f"Blob not found: {identifier}")

        metadata = self._read_metadata(identifier)
        metadata["exists"] = True
        metadata["size_on_disk"] = blob_path.stat().st_size
        return metadata

    def list_blobs(self, prefix: str = "") -> Iterator[str]:
        """List blob identifiers with optional prefix filter."""
        for meta_file in self._meta_dir.glob("*.json"):
            identifier = meta_file.stem
            if prefix and not identifier.startswith(prefix):
                continue
            yield identifier

    # =========================================================================
    # IStorageProvider interface (key-value abstraction for blobs)
    # =========================================================================

    def read(self, key: str) -> Any | None:
        """Read blob data (returns bytes or None)."""
        try:
            return self.download(key)
        except KeyError:
            return None

    def write(self, key: str, value: Any) -> bool:
        """Write blob data (value must be bytes or str)."""
        if isinstance(value, str):
            value = value.encode("utf-8")
        elif not isinstance(value, bytes):
            _log.error("[FileBlobProvider] Write requires bytes or str value")
            return False

        try:
            self.upload(Path(key), value)
            return True
        except Exception as e:  # noqa: BLE001
            _log.error(f"[FileBlobProvider] Write failed: {e}")
            return False

    def delete(self, key: str) -> bool:
        """Delete blob by identifier."""
        blob_path = self._get_blob_path(key)
        meta_path = self._get_meta_path(key)

        try:
            if blob_path.exists():
                blob_path.unlink()
            if meta_path.exists():
                meta_path.unlink()
            return True
        except OSError as e:
            _log.error(f"[FileBlobProvider] Delete failed: {e}")
            return False

    def scan(self, prefix: str) -> Iterator[tuple[str, Any]]:
        """Scan blobs with prefix (returns identifiers only, not data)."""
        for identifier in self.list_blobs(prefix):
            yield (identifier, None)  # Don't load data for scan

    def exists(self, key: str) -> bool:
        """Check if blob exists."""
        return self._get_blob_path(key).exists()

    def close(self) -> None:
        """Close provider (no-op for file-based storage)."""
        _log.info(f"[FileBlobProvider] Closed: {self._root_dir}")

    # =========================================================================
    # Helper methods
    # =========================================================================

    def _guess_content_type(self, path: Path) -> str:
        """Guess content type from file extension."""
        suffix = path.suffix.lower()
        content_types = {
            ".pdf": "application/pdf",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".gif": "image/gif",
            ".json": "application/json",
            ".txt": "text/plain",
            ".html": "text/html",
            ".css": "text/css",
            ".js": "application/javascript",
            ".xml": "application/xml",
            ".zip": "application/zip",
            ".tar": "application/x-tar",
            ".gz": "application/gzip",
        }
        return content_types.get(suffix, "application/octet-stream")

    def __repr__(self) -> str:
        return f"FileBlobProvider(root_dir={self._root_dir})"
