from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class Token(BaseModel):
    access_token: str
    token_type: str

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "operator"

class UserOut(BaseModel):
    id: int
    username: str
    role: str

class SensorReadings(BaseModel):
    readings: List[float]

class PredictionOut(BaseModel):
    energy: float
    purity: float

class OptimizeRequest(BaseModel):
    current_state: List[float]

class OptimizeOut(BaseModel):
    recommended_sp: dict
    expected_energy: float
    expected_purity: float

class AlertOut(BaseModel):
    id: int
    timestamp: datetime
    tag: str
    severity: str
    description: str