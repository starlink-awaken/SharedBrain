import pytest
from unittest.mock import MagicMock, patch
from nucleus.Z_Microkernel.infrastructure.bos_daemon.main import BosDaemon

class TestWorkerScaling:
    @patch("sqlite3.connect")
    @patch("nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm.resize_worker_pool")
    @patch("nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.resolve_db")
    def test_scaling_up_on_backlog(self, mock_path, mock_resize, mock_sqlite_connect):
        daemon = BosDaemon()
        
        # Mock database result: 10 pending tasks
        mock_conn = MagicMock()
        mock_sqlite_connect.return_value.__enter__.return_value = mock_conn
        mock_conn.execute.return_value.fetchone.return_value = (10,)
        
        daemon._process_worker_scaling()
        
        # Should scale up to 8
        mock_resize.assert_called_with(8)

    @patch("sqlite3.connect")
    @patch("nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm.resize_worker_pool")
    @patch("nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.resolve_db")
    def test_scaling_down_on_empty(self, mock_path, mock_resize, mock_sqlite_connect):
        daemon = BosDaemon()
        
        # Mock database result: 0 pending tasks
        mock_conn = MagicMock()
        mock_sqlite_connect.return_value.__enter__.return_value = mock_conn
        mock_conn.execute.return_value.fetchone.return_value = (0,)
        
        daemon._process_worker_scaling()
        
        # Should scale down to 4
        mock_resize.assert_called_with(4)
