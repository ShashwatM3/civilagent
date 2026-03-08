from pydantic import BaseModel
from typing import Optional, Dict, Any

class LoadCaseBase(BaseModel):
    name: str
    type: str # dead, live
    values: Optional[Dict[str, Any]] = None

class LoadCaseCreate(LoadCaseBase):
    project_id: int

class LoadCase(LoadCaseBase):
    id: int
    project_id: int

    class Config:
        from_attributes = True

class LoadCombinationBase(BaseModel):
    name: str
    limit_state: str # ULS, SLS
    expression: str
    factors: Dict[str, float]
    result_kN_m2: Optional[float] = None

class LoadCombinationCreate(LoadCombinationBase):
    project_id: int

class LoadCombination(LoadCombinationBase):
    id: int
    project_id: int

    class Config:
        from_attributes = True
