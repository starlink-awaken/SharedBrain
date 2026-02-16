import sys
import os
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# Add hybrid-cortex to sys.path
# Current file: .../ui-1/api/routers/cortex.py
# Target: .../hybrid-cortex/
cortex_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../hybrid-cortex"))
if cortex_path not in sys.path:
    sys.path.append(cortex_path)

try:
    from hybrid_cortex import HybridCortex
except ImportError as e:
    print(f"Failed to import HybridCortex from {cortex_path}: {e}")
    HybridCortex = None

router = APIRouter(
    prefix="/cortex",
    tags=["cortex"],
    responses={404: {"description": "Not found"}},
)

# Initialize Cortex (Lazy or Eager)
# We use a global instance for simplicity in this MVP
_cortex_instance = None


def get_cortex():
    global _cortex_instance
    if _cortex_instance is None:
        if HybridCortex is None:
            raise HTTPException(status_code=500, detail="HybridCortex module not found")
        # Initialize with root dir of the project if needed, or default
        # Assuming run from ui-1/api, or similar.
        # Ideally we pass the SharedBrain root.
        # Let's try to find SharedBrain root.
        # .../ui-1/api/routers/cortex.py -> .../SharedBrain
        sb_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../"))
        _cortex_instance = HybridCortex(root_dir=sb_root)
    return _cortex_instance


class CortexRequest(BaseModel):
    query: str
    context: Optional[Dict[str, Any]] = {}
    mode: Optional[str] = "auto"


class CortexResponse(BaseModel):
    response: str
    mode: str


@router.post("/process", response_model=CortexResponse)
async def process_query(request: CortexRequest):
    """
    Process a query through the Hybrid Cortex.
    """
    try:
        cortex = get_cortex()
        response = cortex.process(request.query, request.context, request.mode)
        return CortexResponse(response=str(response), mode=request.mode)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def status():
    """
    Check if Cortex is loaded and ready.
    """
    cortex = get_cortex()
    return {"status": "active", "engine": "HybridCortex", "layers": ["L0", "L1", "L2", "L3", "L4"]}
