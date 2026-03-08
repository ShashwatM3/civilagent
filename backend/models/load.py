from sqlalchemy import Column, Integer, String, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from database import Base

class LoadCase(Base):
    __tablename__ = "load_cases"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    name = Column(String)
    type = Column(String) # enum [dead, live]
    values = Column(JSON, nullable=True)

    project = relationship("Project", backref="load_cases")

class LoadCombination(Base):
    __tablename__ = "load_combinations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    name = Column(String)
    limit_state = Column(String) # enum [ULS, SLS]
    expression = Column(String)
    factors = Column(JSON)
    result_kN_m2 = Column(Float, nullable=True)

    project = relationship("Project", backref="load_combinations")
