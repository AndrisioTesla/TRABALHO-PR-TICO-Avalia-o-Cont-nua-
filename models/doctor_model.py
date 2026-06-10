from sqlalchemy import Column, Integer, String
from database.base import Base

class Doctor(Base):
    __tablename__ = "doctors"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    specialty = Column(String(100))
    crm = Column(String(20), unique=True)
    phone = Column(String(20))