from pydantic import BaseModel
from typing import Optional, List

class LayerSchema(BaseModel):
    layer: str
    thickness_mm: Optional[float] = None
    density_kN_m3: Optional[float] = None
    load_kN_m2: Optional[float] = None

class FloorBase(BaseModel):
    level_number: int
    name: str
    elevation_m: float
    buildup: Optional[List[LayerSchema]] = None
    dead_load_kN_m2: Optional[float] = None

class FloorCreate(FloorBase):
    project_id: int

class FloorUpdate(BaseModel):
    buildup: Optional[List[LayerSchema]] = None

class Floor(FloorBase):
    id: int
    project_id: int

    class Config:
        from_attributes = True
