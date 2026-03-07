"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
"""
import json
import logging
import sys
import urllib.error
import urllib.request
from typing import Any

from base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# PyPI_API_Client ≡ External_API_Integration
# 内涵 ≝ {Fetch, Search, Statistics}
# 外延 ≝ {c | c ∈ D-Execution ∧ integrates(c, PyPI_API)}
# 功能 ⊢ {FetchPackage, FetchVersions, FetchStatistics, SearchPackages}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: D-Execution
Constraint: "[!!] PYPI_API_RATE_LIMIT"
Summary: 'PyPI API 客户端 - 集成 PyPI API，支持包信息、版本、下载统计获取'
---

PyPI API Client - PyPI API 客户端

职责:
- 获取包信息
- 获取版本列表
- 获取下载统计
- 搜索包

作者: iFlow CLI
日期: 2026-03-03
状态: 生产就绪
"""

_log = logging.getLogger(__name__)
sys.path.insert(0, "nucleus/Z-Microkernel/organs")
_log = logging.getLogger(__name__)



class PyPIAPIClient(BaseMembrane):
    """PyPI API 客户端 - 集成 PyPI API"""

    def __init__(self):
        """
        初始化 PyPI API 客户端
        """
        super().__init__(metadata_path="D-Execution/organs/pypi_api_client.py")
        self.base_url = "https://pypi.org/pypi"
        self.default_headers = {"Accept": "application/json", "User-Agent": "SharedBrain-BOS/1.0"}

        _log.info("[*] PyPIAPIClient initialized")

    def _make_request(self, endpoint: str) -> dict[str, Any]:
        """
        发送 HTTP 请求到 PyPI API

        Args:
            endpoint: API 端点（如 `requests/json`）

        Returns:
            Dict: API 响应数据
        """
        url = f"{self.base_url}/{endpoint}"
        req = urllib.request.Request(url, headers=self.default_headers)

        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))
                return {"status": "success", "data": data}

        except urllib.error.HTTPError as e:
            error_data = json.loads(e.read().decode("utf-8")) if e.code >= 400 else {}
            return {"status": "error", "message": error_data.get("message", str(e)), "code": e.code}

        except (json.JSONDecodeError, OSError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"status": "error", "message": str(e)}

    def get_package(self, package_name: str) -> dict[str, Any]:
        """
        获取包信息

        Args:
            package_name: 包名称

        Returns:
            Dict: 包信息
        """
        return self._make_request(f"{package_name}/json")

    def get_versions(self, package_name: str) -> list[str]:
        """
        获取版本列表

        Args:
            package_name: 包名称

        Returns:
            List[str]: 版本列表
        """
        result = self.get_package(package_name)
        if result["status"] != "success":
            return []

        versions = list(result["data"].get("releases", {}).keys())
        # 按版本号排序（降序）
        versions.sort(reverse=True)
        return versions

    def get_package_info(self, package_name: str, version: str = None) -> dict[str, Any]:
        """
        获取特定版本的包信息

        Args:
            package_name: 包名称
            version: 版本号（默认最新版本）

        Returns:
            Dict: 包信息
        """
        result = self.get_package(package_name)
        if result["status"] != "success":
            return {}

        data = result["data"]

        # 如果未指定版本，使用最新版本
        if version is None:
            version = data.get("info", {}).get("version")

        # 获取指定版本的信息
        releases = data.get("releases", {})
        if version not in releases:
            return {}

        version_data = releases[version]
        if not version_data:
            return {}

        # 获取最新的上传信息
        latest_upload = version_data[-1] if version_data else {}

        return {
            "name": data.get("info", {}).get("name"),
            "version": version,
            "author": data.get("info", {}).get("author"),
            "author_email": data.get("info", {}).get("author_email"),
            "maintainer": data.get("info", {}).get("maintainer"),
            "maintainer_email": data.get("info", {}).get("maintainer_email"),
            "home_page": data.get("info", {}).get("home_page"),
            "license": data.get("info", {}).get("license"),
            "summary": data.get("info", {}).get("summary"),
            "description": data.get("info", {}).get("description"),
            "keywords": data.get("info", {}).get("keywords"),
            "platform": data.get("info", {}).get("platform"),
            "requires_python": data.get("info", {}).get("requires_python"),
            "upload_time": latest_upload.get("upload_time"),
            "python_version": latest_upload.get("python_version"),
            "filename": latest_upload.get("filename"),
            "size": latest_upload.get("size"),
            "packagetype": latest_upload.get("packagetype"),
        }

    def get_dependencies(self, package_name: str, version: str = None) -> dict[str, str]:
        """
        获取依赖信息

        Args:
            package_name: 包名称
            version: 版本号

        Returns:
            Dict[str, str]: 依赖字典（包名 -> 版本要求）
        """
        result = self.get_package(package_name)
        if result["status"] != "success":
            return {}

        # 如果未指定版本，使用最新版本
        if version is None:
            version = result["data"].get("info", {}).get("version")

        # 获取依赖信息
        info = result["data"].get("info", {})
        requires_dist = info.get("requires_dist", [])

        dependencies = {}
        if requires_dist:
            for req in requires_dist:
                # 简化处理：提取包名和版本要求
                # 例如: "requests>=2.25.0,<3.0.0" -> {"requests": ">=2.25.0,<3.0.0"}
                parts = req.split(";")
                main_req = parts[0]

                # 提取包名
                package = main_req.split(">")[0].split("<")[0].split("=")[0].split("[")[0].strip()
                dependencies[package] = main_req[len(package) :].strip()

        return dependencies

    def get_download_stats(self, package_name: str, version: str = None) -> dict[str, Any]:
        """
        获取下载统计（需要使用 BigQuery API，这里提供简化版本）

        Args:
            package_name: 包名称
            version: 版本号

        Returns:
            Dict: 下载统计信息
        """
        # 简化实现：返回包信息中的基本统计
        result = self.get_package(package_name)
        if result["status"] != "success":
            return {}

        data = result["data"]
        info = data.get("info", {})

        return {
            "name": info.get("name"),
            "version": info.get("version"),
            "classifiers": info.get("classifiers", []),
            "requires_python": info.get("requires_python"),
            "note": "详细下载统计需要使用 BigQuery API，此处仅提供基本信息",
        }

    def search_packages(self, query: str, page: int = 1, per_page: int = 20) -> dict[str, Any]:
        """
        搜索包

        Args:
            query: 搜索关键词
            page: 页码
            per_page: 每页数量

        Returns:
            Dict: 搜索结果
        """
        url = f"{self.base_url}/search"
        params = {"q": query, "page": page, "per_page": per_page}
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        full_url = f"{url}?{query_string}"

        req = urllib.request.Request(full_url, headers=self.default_headers)

        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))
                return {"status": "success", "data": data}

        except urllib.error.HTTPError as e:
            error_data = json.loads(e.read().decode("utf-8")) if e.code >= 400 else {}
            return {"status": "error", "message": error_data.get("message", str(e)), "code": e.code}

        except (json.JSONDecodeError, OSError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"status": "error", "message": str(e)}

    def get_package_stats(self, package_name: str) -> dict[str, Any]:
        """
        获取包统计信息

        Args:
            package_name: 包名称

        Returns:
            Dict: 统计信息
        """
        result = self.get_package(package_name)
        if result["status"] != "success":
            return {}

        data = result["data"]
        info = data.get("info", {})
        releases = data.get("releases", {})

        return {
            "name": info.get("name"),
            "version": info.get("version"),
            "versions_count": len(releases),
            "author": info.get("author"),
            "maintainer": info.get("maintainer"),
            "license": info.get("license"),
            "summary": info.get("summary"),
            "home_page": info.get("home_page"),
            "requires_python": info.get("requires_python"),
            "keywords": info.get("keywords"),
            "first_release": min([r[0].get("upload_time") for r in releases.values() if r])
            if releases
            else None,
            "last_release": max([r[-1].get("upload_time") for r in releases.values() if r])
            if releases
            else None,
        }

    def validate_internal_state(self) -> bool:
        """验证内部状态"""
        return self.base_url.startswith("https://pypi.org/pypi")


# 全局单例
PyPIClient = PyPIAPIClient()
