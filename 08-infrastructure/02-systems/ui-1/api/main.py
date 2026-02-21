from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from dashboard_api import (
    get_dashboard_metrics, 
    get_matrix_data, 
    _load_phase3_gates_status,
    _load_skills_matrix,
    _load_memory_sync_status,
    _load_governance_compliance,
    _load_system_overview,
    _load_capability_map,
    _load_ils_intercepts,
    _load_distilled_reports
)
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api-gateway")

app = FastAPI(
    title="SharedBrain Neural API Gateway",
    description="Unified API for system observability",
    version="2.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/dashboard")
async def dashboard():
    logger.info("Serving dashboard metrics")
    return get_dashboard_metrics()

@app.get("/api/matrix")
async def matrix():
    return get_matrix_data()

@app.get("/api/system/overview")
async def overview():
    return _load_system_overview()

@app.get("/api/system/capabilities")
async def capabilities():
    return _load_capability_map()

@app.get("/api/skills")
async def skills():
    return _load_skills_matrix()

@app.get("/api/memory/sync")
async def memory_sync():
    return _load_memory_sync_status()

@app.get("/api/governance/compliance")
async def governance():
    return _load_governance_compliance()

@app.get("/api/governance/intercepts")
async def intercepts(limit: int = 20):
    return _load_ils_intercepts(limit)

@app.get("/api/knowledge/reports")
async def reports(limit: int = 10):
    return _load_distilled_reports(limit)

@app.get("/api/phase3/gates")
async def phase3():
    return _load_phase3_gates_status()

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Neural API Gateway on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
