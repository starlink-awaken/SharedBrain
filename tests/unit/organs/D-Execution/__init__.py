from __future__ import annotations
# Package marker — ensures pytest derives unique module names for every
# test file under this directory (e.g. D-Execution.test_worker_pool,
# D-Execution.test_runtime_import_hygiene) so they never collide with
# identically-named files in sibling directories.
#
# Keep nested test directories like engine/ non-packaged: an extra
# engine/__init__.py collapses those files into a top-level engine.*
# package under pytest prepend mode and makes them vulnerable to
# sys.path ordering collisions from other suites.
