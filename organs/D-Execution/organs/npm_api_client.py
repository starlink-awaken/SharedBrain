# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# NPM_API_Client ≡ External_API_Integration
# 内涵 ≝ {Fetch, Search, Version}
# 外延 ≝ {c | c ∈ D-Execution ∧ integrates(c, NPM_API)}
# 功能 ⊢ {FetchPackage, FetchVersions, FetchDependencies, SearchPackages}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: D-Execution
Constraint: "[!!] NPM_API_RATE_LIMIT"
Summary: 'NPM API 客户端 - 集成 NPM API，支持包信息、版本、依赖获取'
---

NPM API Client - NPM API 客户端

职责:
- 获取包信息
- 获取版本列表
- 获取依赖信息
- 搜索包

作者: iFlow CLI
日期: 2026-03-03
状态: 生产就绪
"""
import json
import sys
import urllib.error
import urllib.request
from typing import Any

sys.path.insert(0, 'nucleus/Z-Microkernel/organs')
from base_membrane import BaseMembrane


class NPMAPIClient(BaseMembrane):
    """NPM API 客户端 - 集成 NPM API"""

    def __init__(self):
        """
        初始化 NPM API 客户端
        """
        super().__init__(metadata_path="D-Execution/organs/npm_api_client.py")
        self.base_url = "https://registry.npmjs.org"
        self.default_headers = {
            'Accept': 'application/vnd.npm.install-v1+json',
            'User-Agent': 'SharedBrain-BOS/1.0'
        }

        print("[*] NPMAPIClient initialized")

    def _make_request(self, endpoint: str, version: str = 'latest') -> dict[str, Any]:
        """
        发送 HTTP 请求到 NPM API

        Args:
            endpoint: API 端点（如 `react`）
            version: 包版本

        Returns:
            Dict: API 响应数据
        """
        url = f"{self.base_url}/{endpoint}"
        if version != 'latest':
            url = f"{url}/{version}"

        req = urllib.request.Request(url, headers=self.default_headers)

        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                return {
                    'status': 'success',
                    'data': data
                }

        except urllib.error.HTTPError as e:
            try:
                error_data = json.loads(e.read().decode('utf-8')) if e.code >= 400 else {}
            except json.JSONDecodeError:
                error_data = {}
            return {
                'status': 'error',
                'message': error_data.get('message', str(e)),
                'code': e.code
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    def get_package(self, package_name: str, version: str = 'latest') -> dict[str, Any]:
        """
        获取包信息

        Args:
            package_name: 包名称
            version: 包版本（默认 latest）

        Returns:
            Dict: 包信息
        """
        return self._make_request(package_name, version)

    def get_versions(self, package_name: str) -> list[str]:
        """
        获取版本列表

        Args:
            package_name: 包名称

        Returns:
            List[str]: 版本列表
        """
        result = self._make_request(package_name)
        if result['status'] != 'success':
            return []

        versions = list(result['data'].get('versions', {}).keys())
        # 按版本号排序（降序）
        versions.sort(reverse=True)
        return versions

    def get_dependencies(self, package_name: str, version: str = 'latest') -> dict[str, str]:
        """
        获取依赖信息

        Args:
            package_name: 包名称
            version: 包版本

        Returns:
            Dict[str, str]: 依赖字典（包名 -> 版本要求）
        """
        result = self.get_package(package_name, version)
        if result['status'] != 'success':
            return {}

        # 获取指定版本的依赖
        version_data = result['data'].get('versions', {}).get(version, {})
        dependencies = version_data.get('dependencies', {})

        return dependencies

    def get_all_dependencies(self, package_name: str, version: str = 'latest',
                           depth: int = 0, max_depth: int = 5) -> dict[str, Any]:
        """
        获取完整的依赖树

        Args:
            package_name: 包名称
            version: 包版本
            depth: 当前深度
            max_depth: 最大深度

        Returns:
            Dict[str, Any]: 依赖树
        """
        if depth > max_depth:
            return {}

        dependencies = self.get_dependencies(package_name, version)
        if not dependencies:
            return {}

        tree = {}
        for dep_name, dep_version in dependencies.items():
            tree[dep_name] = {
                'version': dep_version,
                'dependencies': self.get_all_dependencies(
                    dep_name,
                    dep_version.replace('^', '').replace('~', '').replace('>=', ''),
                    depth + 1,
                    max_depth
                )
            }

        return tree

    def search_packages(self, query: str, size: int = 20, from_: int = 0) -> dict[str, Any]:
        """
        搜索包

        Args:
            query: 搜索关键词
            size: 返回结果数量
            from_: 偏移量

        Returns:
            Dict: 搜索结果
        """
        url = f"{self.base_url}/-/v1/search"
        params = {
            'text': query,
            'size': size,
            'from': from_
        }
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        full_url = f"{url}?{query_string}"

        req = urllib.request.Request(full_url, headers=self.default_headers)

        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                return {
                    'status': 'success',
                    'data': data
                }

        except urllib.error.HTTPError as e:
            error_data = json.loads(e.read().decode('utf-8')) if e.code >= 400 else {}
            return {
                'status': 'error',
                'message': error_data.get('message', str(e)),
                'code': e.code
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    def get_package_stats(self, package_name: str) -> dict[str, Any]:
        """
        获取包统计信息

        Args:
            package_name: 包名称

        Returns:
            Dict: 统计信息
        """
        result = self.get_package(package_name)
        if result['status'] != 'success':
            return {}

        data = result['data']
        return {
            'name': data.get('name'),
            'version': data.get('dist-tags', {}).get('latest'),
            'versions_count': len(data.get('versions', {})),
            'description': data.get('description'),
            'keywords': data.get('keywords', []),
            'author': data.get('author', {}).get('name'),
            'license': data.get('license'),
            'repository': data.get('repository', {}).get('url'),
            'homepage': data.get('homepage'),
            'last_modified': data.get('time', {}).get('modified')
        }

    def validate_internal_state(self) -> bool:
        """验证内部状态"""
        return self.base_url.startswith('https://registry.npmjs.org')


# 全局单例
NPMClient = NPMAPIClient()
