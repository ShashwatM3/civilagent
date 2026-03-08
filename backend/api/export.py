from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database import get_db
import models
import os

router = APIRouter(prefix="/projects", tags=["export"])

@router.post("/{project_id}/export/excel")
def export_excel(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    from services.export_generator import generate_excel
    file_path = generate_excel(db_project, db)
    return FileResponse(file_path, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename=os.path.basename(file_path))

@router.post("/{project_id}/export/pdf")
def export_pdf(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    from services.export_generator import generate_pdf
    file_path = generate_pdf(db_project, db)
    return FileResponse(file_path, media_type="application/pdf", filename=os.path.basename(file_path))
