import logging
import sqlite3
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/organs/bayesian_updater.py'
Tags:
- auto-metadata
---
"""

_log = logging.getLogger(__name__)

class BayesianUpdater:
    def __init__(self):
        self.weights = {}
        self.perf_db = str(ProjectPaths.get_core_db_path("performance.db"))
        self._init_db()
        _log.info("BayesianUpdater initialized")

    def _init_db(self):
        conn = sqlite3.connect(self.perf_db)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS performance_log (id INTEGER, role_id TEXT, score REAL)"
        )
        conn.commit()
        conn.close()

    def record_performance(self, role_id, mat_ids, score):
        _log.info("Recording perf: {role_id} -> {score}")
        conn = sqlite3.connect(self.perf_db)
        conn.execute("INSERT INTO performance_log (role_id, score) VALUES (?, ?)", (role_id, score))
        conn.commit()
        conn.close()
