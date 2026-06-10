from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database.base import Base

class Triage(Base):
    __tablename__ = "triages"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    symptoms = Column(String(500))
    fever = Column(Float)
    oxygen_sat = Column(Float)
    systolic_bp = Column(Integer)
    diastolic_bp = Column(Integer)
    heart_rate = Column(Integer)
    pain_level = Column(Integer)
    priority = Column(String(20))   # Emergência, Urgente, Normal
    created_at = Column(DateTime)
    
    patient = relationship("Patient", back_populates="triages")