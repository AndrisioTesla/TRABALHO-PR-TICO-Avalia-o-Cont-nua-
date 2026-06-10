from sqlalchemy import Column, Integer, String, Date
from sqlalchemy.orm import relationship
from database.base import Base

class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(10))
    phone = Column(String(20))
    address = Column(String(200))
    created_at = Column(Date)
    
    medical_records = relationship("MedicalRecord", back_populates="patient")
    triages = relationship("Triage", back_populates="patient")