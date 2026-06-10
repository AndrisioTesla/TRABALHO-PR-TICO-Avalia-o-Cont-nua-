from typing import List, Optional
from models.medical_record_model import MedicalRecord
from repositories.medical_record_repository import MedicalRecordRepository

class MedicalRecordService:
    def __init__(self):
        self.repo = MedicalRecordRepository()
    
    def get_all(self) -> List[MedicalRecord]:
        """Retorna todos os prontuários"""
        return self.repo.get_all()
    
    def get_by_id(self, record_id: int) -> Optional[MedicalRecord]:
        """Busca prontuário por ID"""
        return self.repo.get(record_id)
    
    def create_record(self, data: dict) -> MedicalRecord:
        """Cria um novo prontuário"""
        record = MedicalRecord(
            patient_id=data["patient_id"],
            diagnosis=data.get("diagnosis", ""),
            prescription=data.get("prescription", ""),
            exams=data.get("exams", ""),
            notes=data.get("notes", ""),
            date=data["date"]
        )
        return self.repo.add(record)
    
    def update_record(self, record_id: int, data: dict) -> Optional[MedicalRecord]:
        """Atualiza um prontuário existente"""
        record = self.repo.get(record_id)
        if not record:
            return None
        for key, value in data.items():
            if hasattr(record, key):
                setattr(record, key, value)
        return self.repo.update(record)
    
    def delete_record(self, record_id: int) -> bool:
        """Remove um prontuário"""
        return self.repo.delete(record_id) is not None