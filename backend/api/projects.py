from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
import os

router = APIRouter(prefix="/projects", tags=["projects"])

@router.get("/", response_model=list[schemas.Project])
def get_projects(db: Session = Depends(get_db)):
    return db.query(models.Project).order_by(models.Project.created_at.desc()).all()

@router.post("/", response_model=schemas.Project)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db)):
    db_project = models.Project(**project.model_dump())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.post("/{project_id}/upload-ifc")
def upload_ifc(project_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Save file temporarily (needs uploads dir)
    uploads_dir = "uploads"
    os.makedirs(uploads_dir, exist_ok=True)
    file_path = os.path.join(uploads_dir, f"{project_id}_{file.filename}")
    
    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())
        
    db_project.ifc_file_path = file_path
    db.commit() # Save path before parsing
    
    # Trigger IFC parsing service
    try:
        from services.ifc_parser import parse_ifc
        parse_ifc(file_path, db_project, db)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Failed to parse IFC file. Please ensure it is an IFC2X3 or IFC4 schema block. Error: {str(e)}")
    
    db_project.status = "parsed"
    db.commit()
    return {"message": "IFC uploaded and parsed successfully."}

@router.get("/{project_id}/floors", response_model=list[schemas.Floor])
def get_floors(project_id: int, db: Session = Depends(get_db)):
    return db.query(models.Floor).filter(models.Floor.project_id == project_id).order_by(models.Floor.level_number).all()

