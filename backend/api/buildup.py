from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
from pydantic import BaseModel
from typing import List, Dict, Any

router = APIRouter(prefix="/projects", tags=["buildup"])

class BuildupSubmit(BaseModel):
    floor_id: int
    layers: List[Dict[str, Any]] # { layer, thickness_mm, density_kN_m3, load_kN_m2 }

@router.post("/{project_id}/floor-buildup")
def submit_floor_buildup(project_id: int, buildups: List[BuildupSubmit], db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    for buildup in buildups:
        db_floor = db.query(models.Floor).filter(models.Floor.id == buildup.floor_id, models.Floor.project_id == project_id).first()
        if db_floor:
            db_floor.buildup = buildup.layers
            from calculations.dead_load import calculate_dead_load
            db_floor.dead_load_kN_m2 = calculate_dead_load(buildup.layers)
            
    db.commit()
    return {"message": "Floor buildups saved"}
