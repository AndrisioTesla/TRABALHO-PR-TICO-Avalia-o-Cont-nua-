from sqlalchemy import Column, Integer, String, Float, DateTime
from database.base import Base

class AIPrediction(Base):
    __tablename__ = "ai_predictions"
    id = Column(Integer, primary_key=True)
    input_data = Column(String(1000))
    predicted_priority = Column(String(20))
    confidence = Column(Float)
    created_at = Column(DateTime)