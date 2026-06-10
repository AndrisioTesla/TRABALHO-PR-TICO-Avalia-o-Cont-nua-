from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database.base import Base

class MedicalRecord(Base):
    __tablename__ = "medical_records"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    diagnosis = Column(String(500))
    prescription = Column(Text)
    exams = Column(Text)
    notes = Column(Text)
    date = Column(DateTime)
    
    patient = relationship("Patient", back_populates="medical_records")