from sqlalchemy import Column, Integer, String, DateTime, JSON
from datetime import datetime
from database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    ifc_file_path = Column(String, nullable=True)
    config = Column(JSON, nullable=True) # { city, building_height_m (optional) }
    status = Column(String, default="uploaded") # enum [uploaded, parsed, confirmed, calculated, exported]
