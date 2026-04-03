# ---
# domain: shared-brain-bos
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def load_dash_named_test_module(wrapper_file: str, dash_domain: str, target_filename: str) -> None:
    wrapper_path = Path(wrapper_file).resolve()
    target_path = wrapper_path.parents[1] / dash_domain / target_filename
    if not target_path.exists():
        raise ImportError(f"Cannot find dash-named test module: {target_path}")

    module_name = f"_compat_{dash_domain.replace('-', '_')}_{target_path.stem}"
    spec = importlib.util.spec_from_file_location(module_name, target_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load dash-named test module from {target_path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
