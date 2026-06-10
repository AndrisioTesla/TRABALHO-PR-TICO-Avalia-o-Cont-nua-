from abstract.abstract_service import AbstractService
from repositories.patient_repository import PatientRepository
from datetime import date

class PatientService(AbstractService):
    def __init__(self):
        repo = PatientRepository()
        super().__init__(repo)
        self.patient_repo = repo
    
    def create_patient(self, data: dict):
        if not data.get("name"):
            raise ValueError("Nome é obrigatório")
        age = data.get("age", 0)
        if age < 0 or age > 120:
            raise ValueError("Idade inválida (0-120)")
        # Adicionar data de criação se não vier
        if "created_at" not in data or data["created_at"] is None:
            data["created_at"] = date.today()
        return self.create(data)
    
    def search_by_name(self, name: str):
        return self.patient_repo.search_by_name(name)
    
    def get_average_age(self):
        return self.patient_repo.get_average_age()
    
    def get_statistics(self):
        all_patients = self.get_all()
        total = len(all_patients)
        avg_age = self.get_average_age()
        return {
            "total": total,
            "avg_age": avg_age
        }