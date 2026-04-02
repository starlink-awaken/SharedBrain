from pydantic import BaseModel

class Intent(BaseModel):
    id: str
    description: str
    goal: str
    constraints: list[str]
    created_at: float

class Experience(BaseModel):
    id: str
    intent_id: str
    action: str
    result: str
    utility: float
    duration_ms: float
    created_at: float

class UtilityLedger(BaseModel):
    total_utility: float
    history: list[Experience]
