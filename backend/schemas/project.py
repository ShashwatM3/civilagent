from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class ProjectBase(BaseModel):
    name: str

class ProjectCreate(ProjectBase):
    config: Optional[Dict[str, Any]] = None

class ProjectUpdate(BaseModel):
    status: Optional[str] = None
    config: Optional[Dict[str, Any]] = None

class Project(ProjectBase):
    id: int
    created_at: datetime
    ifc_file_path: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    status: str

    class Config:
        from_attributes = True
