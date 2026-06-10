from abstract.abstract_repository import AbstractRepository
from models.patient_model import Patient
from sqlalchemy import func

class PatientRepository(AbstractRepository):
    def __init__(self):
        super().__init__(Patient)
    
    def search_by_name(self, name: str):
        return self.db.query(Patient).filter(Patient.name.contains(name)).all()
    
    def get_average_age(self):
        return self.db.query(func.avg(Patient.age)).scalar() or 0