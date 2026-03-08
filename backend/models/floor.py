from sqlalchemy import Column, Integer, String, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from database import Base

class Floor(Base):
    __tablename__ = "floors"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    level_number = Column(Integer)
    name = Column(String)
    elevation_m = Column(Float)
    buildup = Column(JSON, nullable=True) # array of { layer, thickness_mm, density_kN_m3, load_kN_m2 }
    dead_load_kN_m2 = Column(Float, nullable=True)

    project = relationship("Project", backref="floors")
