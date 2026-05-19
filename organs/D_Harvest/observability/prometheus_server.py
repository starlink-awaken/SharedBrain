from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Prometheus Server ≡ Server
# 内涵 ≝ {Prometheus, Server}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PrometheusServer)}
# 功能 ⊢ {Prometheus_Server, Init_Prometheus, Validate_Server}
# =============================================================================

# ---
# domain: D-Harvest
# layer: observability
# status: active
# ---

"""
Prometheus指标HTTP端点服务器

提供/metrics端点供Prometheus抓取，支持多线程并发访问。

特性：
- 纯Python HTTP服务器（无额外依赖）
- 线程安全
- 可配置端口
- 优雅关闭
"""

import logging
import threading
from collections.abc import Callable
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer

from .metrics_collector import HarvestMetricsCollector, get_global_collector

logger = logging.getLogger(__name__)


class PrometheusHandler:
    """WSGI应用：处理Prometheus抓取请求"""

    def __init__(self, collector: HarvestMetricsCollector | None = None) -> None:
        """
        初始化处理器

        Args:
            collector: 指标收集器（默认使用全局实例）
        """
        self.collector = collector or get_global_collector()

    def __call__(
        self,
        environ: dict[str, str],
        start_response: Callable[[str, list[tuple[str, str]]], object],
    ) -> list[bytes]:
        """
        WSGI入口点

        Args:
            environ: WSGI环境字典
            start_response: 响应启动函数

        Returns:
            响应体字节数组
        """
        path = environ.get("PATH_INFO", "/")

        # 只响应/metrics端点
        if path == "/metrics":
            return self._serve_metrics(start_response)

        # 其他路径返回404
        return self._serve_not_found(start_response)

    def _serve_metrics(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], object],
    ) -> list[bytes]:
        """提供Prometheus指标"""
        try:
            metrics_data = self.collector.export_prometheus()
            response_body = metrics_data.encode("utf-8")

            start_response(
                "200 OK",
                [
                    ("Content-Type", "text/plain; version=0.0.4; charset=utf-8"),
                    ("Content-Length", str(len(response_body))),
                ],
            )

            return [response_body]

        except (OSError, RuntimeError, ValueError, TypeError) as e:
            logger.error(f"Error serving metrics: {e}")
            start_response(
                "500 Internal Server Error",
                [("Content-Type", "text/plain"), ("Content-Length", "0")],
            )
            return [b""]

    def _serve_not_found(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], object],
    ) -> list[bytes]:
        """返回404"""
        body = b"404 Not Found - Use /metrics for Prometheus scraping\n"
        start_response(
            "404 Not Found",
            [("Content-Type", "text/plain"), ("Content-Length", str(len(body)))],
        )
        return [body]


class QuietWSGIHandler(WSGIRequestHandler):
    """静默WSGI处理器（减少日志噪音）"""

    def log_message(self, format: str, *args: object) -> None:
        """只记录错误，不记录每个请求"""
        if args[1] != "200":
            logger.warning(f"Prometheus server: {format % args}")


class PrometheusServer:
    """
    Prometheus指标HTTP服务器

    轻量级HTTP服务器，提供/metrics端点。

    Example:
        server = PrometheusServer(port=9090)
        server.start()
        # ... 运行你的应用 ...
        server.stop()
    """

    DEFAULT_HOST = "0.0.0.0"
    DEFAULT_PORT = 9090

    def __init__(
        self,
        host: str = DEFAULT_HOST,
        port: int = DEFAULT_PORT,
        collector: HarvestMetricsCollector | None = None,
    ) -> None:
        """
        初始化服务器

        Args:
            host: 监听地址（默认所有接口）
            port: 监听端口
            collector: 指标收集器（默认使用全局实例）
        """
        self.host = host
        self.port = port
        self.app = PrometheusHandler(collector)
        self._server: WSGIServer | None = None
        self._thread: threading.Thread | None = None
        self._running = False
        self._lock = threading.Lock()

    def start(self, block: bool = False, *, _warn: bool = True) -> None:
        """
        启动HTTP服务器

        Args:
            block: 是否阻塞等待（用于测试）
            _warn: 内部标志，避免与contextlib.block冲突
        """
        with self._lock:
            if self._running:
                logger.warning(f"Prometheus server already running on {self.host}:{self.port}")
                return

            try:
                self._server = WSGIServer((self.host, self.port), QuietWSGIHandler)
                self._server.set_app(self.app)

                if block:
                    # 阻塞模式（用于测试）
                    self._running = True
                    logger.info(f"Prometheus metrics server running on http://{self.host}:{self.port}/metrics")
                    self._server.serve_forever()
                else:
                    # 非阻塞模式：启动后台线程
                    self._thread = threading.Thread(
                        target=self._run_server,
                        name="PrometheusServer",
                        daemon=True,
                    )
                    self._thread.start()
                    self._running = True
                    logger.info(f"Prometheus metrics server started on http://{self.host}:{self.port}/metrics")

            except OSError as e:
                logger.error(f"Failed to start Prometheus server on port {self.port}: {e}")
                raise

    def _run_server(self) -> None:
        """服务器线程运行函数"""
        if self._server:
            self._server.serve_forever()

    def stop(self, timeout: float = 5.0) -> None:
        """
        停止HTTP服务器

        Args:
            timeout: 等待关闭的超时时间（秒）
        """
        with self._lock:
            if not self._running:
                return

            logger.info("Stopping Prometheus metrics server...")

            if self._server:
                self._server.shutdown()
                self._server.server_close()

            if self._thread:
                self._thread.join(timeout=timeout)
                if self._thread.is_alive():
                    logger.warning("Prometheus server thread did not stop within timeout")

            self._running = False
            self._server = None
            self._thread = None

            logger.info("Prometheus metrics server stopped")

    @property
    def is_running(self) -> bool:
        """检查服务器是否运行中"""
        return self._running

    @property
    def metrics_url(self) -> str:
        """获取metrics端点URL"""
        return f"http://{self.host}:{self.port}/metrics"


class PrometheusServerMixin:
    """
    Prometheus服务器混入类

    为现有类添加Prometheus服务器能力。

    Example:
        class MyService(PrometheusServerMixin):
            def __init__(self):
                super().__init__(prometheus_port=9090)
                # ...
    """

    def __init__(
        self,
        prometheus_host: str = "0.0.0.0",
        prometheus_port: int = 9090,
        prometheus_enabled: bool = True,
        **kwargs: object,
    ) -> None:
        """
        初始化混入

        Args:
            prometheus_host: Prometheus服务器地址
            prometheus_port: Prometheus服务器端口
            prometheus_enabled: 是否启用Prometheus服务器
        """
        super().__init__(**kwargs)
        self._prometheus_enabled = prometheus_enabled
        self._prometheus_server: PrometheusServer | None = None

        if prometheus_enabled:
            self._prometheus_server = PrometheusServer(
                host=prometheus_host,
                port=prometheus_port,
                collector=get_global_collector(),
            )

    def start_prometheus_server(self) -> None:
        """启动Prometheus服务器"""
        if self._prometheus_server and not self._prometheus_server.is_running:
            self._prometheus_server.start()

    def stop_prometheus_server(self) -> None:
        """停止Prometheus服务器"""
        if self._prometheus_server:
            self._prometheus_server.stop()


def start_prometheus_server(
    host: str = "0.0.0.0",
    port: int = 9090,
    block: bool = False,
) -> PrometheusServer:
    """
    便捷函数：启动Prometheus服务器

    Args:
        host: 监听地址
        port: 监听端口
        block: 是否阻塞等待

    Returns:
        PrometheusServer实例

    Example:
        server = start_prometheus_server(port=9090)
    """
    server = PrometheusServer(host=host, port=port)
    server.start(block=block)
    return server
