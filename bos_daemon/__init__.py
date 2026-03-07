"""B-OS Daemon package — health server + FastAPI RPC application."""

from bos_daemon.main import BosDaemon, metrics

__all__ = ["BosDaemon", "metrics"]
