from pydantic import BaseModel
from typing import Optional

class RoomBase(BaseModel):
    ifc_guid: str
    name: str
    area_m2: float

class RoomCreate(RoomBase):
    floor_id: int
    inferred_occupancy: Optional[str] = None
    inference_confidence: Optional[float] = None

class RoomUpdate(BaseModel):
    confirmed_occupancy: Optional[str] = None

class Room(RoomBase):
    id: int
    floor_id: int
    inferred_occupancy: Optional[str] = None
    inference_confidence: Optional[float] = None
    confirmed_occupancy: Optional[str] = None
    live_load_kN_m2: Optional[float] = None

    class Config:
        from_attributes = True
