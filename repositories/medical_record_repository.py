from abstract.abstract_repository import AbstractRepository
from models.medical_record_model import MedicalRecord

class MedicalRecordRepository(AbstractRepository):
    def __init__(self):
        super().__init__(MedicalRecord)