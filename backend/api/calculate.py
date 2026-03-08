from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
from calculations.combinations import calculate_combinations

router = APIRouter(prefix="/projects", tags=["calculate"])

@router.post("/{project_id}/calculate")
def calculate_loads(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    db_rooms = db.query(models.Room).join(models.Floor).filter(models.Floor.project_id == project_id).all()
    unconfirmed = [r for r in db_rooms if not r.confirmed_occupancy]
    if unconfirmed:
        raise HTTPException(status_code=400, detail="Cannot calculate: unconfirmed rooms.")
        
    # We could store detailed loads in DB, but for MVP we compute on the fly or we save governing combinations
    db_project.status = "calculated"
    db.commit()
    return {"message": "Calculation complete"}

@router.get("/{project_id}/load-schedule")
def get_load_schedule(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    floors = db.query(models.Floor).filter(models.Floor.project_id == project_id).all()
    floor_dict = {f.id: {"name": f.name, "level": f.level_number, "dead_load": f.dead_load_kN_m2 or 0.0} for f in floors}
    
    rooms = db.query(models.Room).filter(models.Room.floor_id.in_(floor_dict.keys())).all()
    
    results = []
    for r in rooms:
        floor_data = floor_dict.get(r.floor_id, {})
        dead_load = floor_data.get("dead_load", 0.0)
        live_load = r.live_load_kN_m2 or 0.0
        
        combos = calculate_combinations(dead_load, live_load)
        
        results.append({
            "room_id": r.id,
            "floor_level": floor_data.get("level"),
            "room_name": r.name,
            "area_m2": r.area_m2,
            "dead_load_kN_m2": dead_load,
            "live_load_kN_m2": live_load,
            "uls_governing": combos["governing_uls"],
            "sls_governing": combos["governing_sls"],
            "all_combinations": combos["combinations"]
        })
        
    results.sort(key=lambda x: (x["floor_level"], x["room_name"]))
    return results
