from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
from typing import List

router = APIRouter(prefix="/projects", tags=["rooms"])

@router.get("/{project_id}/rooms", response_model=List[schemas.Room])
def get_rooms(project_id: int, db: Session = Depends(get_db)):
    floors = db.query(models.Floor).filter(models.Floor.project_id == project_id).all()
    if not floors:
        return []
    floor_ids = [f.id for f in floors]
    rooms = db.query(models.Room).filter(models.Room.floor_id.in_(floor_ids)).all()
    return rooms

@router.get("/{project_id}/rooms/pending", response_model=List[schemas.Room])
def get_pending_rooms(project_id: int, db: Session = Depends(get_db)):
    floors = db.query(models.Floor).filter(models.Floor.project_id == project_id).all()
    if not floors:
        return []
    floor_ids = [f.id for f in floors]
    rooms = db.query(models.Room).filter(
        models.Room.floor_id.in_(floor_ids),
        models.Room.confirmed_occupancy.is_(None)
    ).all()
    return rooms

@router.put("/{project_id}/rooms/{room_id}", response_model=schemas.Room)
def update_room(project_id: int, room_id: int, room_update: schemas.RoomUpdate, db: Session = Depends(get_db)):
    db_room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not db_room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    if room_update.confirmed_occupancy is not None:
        db_room.confirmed_occupancy = room_update.confirmed_occupancy
        # Compute live load
        from calculations.live_load import get_live_load
        db_room.live_load_kN_m2 = get_live_load(db_room.confirmed_occupancy)
    
    db.commit()
    db.refresh(db_room)
    return db_room
