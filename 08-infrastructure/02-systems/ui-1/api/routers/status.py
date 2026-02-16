from fastapi import APIRouter
import os
from pathlib import Path

router = APIRouter(prefix="/status", tags=["status"])

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../"))


@router.get("/")
async def get_system_status():
    checks = {
        "cortex": (Path(ROOT_DIR) / "08-infrastructure/02-systems/cortex").exists(),
        "mnemosyne": (Path(ROOT_DIR) / "08-infrastructure/02-systems/mnemosyne").exists(),
        "ui-1": (Path(ROOT_DIR) / "08-infrastructure/02-systems/ui-1").exists(),
    }

    overall_status = "operational" if all(checks.values()) else "degraded"

    return {"status": overall_status, "components": checks}

    overall_status = "operational" if all(checks.values()) else "degraded"

    return {"status": overall_status, "components": checks}
