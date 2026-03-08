from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    floor_id = Column(Integer, ForeignKey("floors.id"))
    ifc_guid = Column(String, index=True)
    name = Column(String)
    area_m2 = Column(Float)
    inferred_occupancy = Column(String, nullable=True)
    inference_confidence = Column(Float, nullable=True)
    confirmed_occupancy = Column(String, nullable=True)
    live_load_kN_m2 = Column(Float, nullable=True)

    floor = relationship("Floor", backref="rooms")
