from typing import List, Optional
from models.doctor_model import Doctor
from repositories.doctor_repository import DoctorRepository

class DoctorService:
    def __init__(self):
        self.repo = DoctorRepository()
    
    def get_all(self) -> List[Doctor]:
        """Retorna todos os médicos"""
        return self.repo.get_all()
    
    def get_by_id(self, doctor_id: int) -> Optional[Doctor]:
        """Busca médico por ID"""
        return self.repo.get(doctor_id)
    
    def create_doctor(self, data: dict) -> Doctor:
        """Cria um novo médico"""
        doctor = Doctor(
            name=data["name"],
            specialty=data.get("specialty", ""),
            crm=data.get("crm", ""),
            phone=data.get("phone", "")
        )
        return self.repo.add(doctor)
    
    def update_doctor(self, doctor_id: int, data: dict) -> Optional[Doctor]:
        """Atualiza um médico existente"""
        doctor = self.repo.get(doctor_id)
        if not doctor:
            return None
        if "name" in data:
            doctor.name = data["name"]
        if "specialty" in data:
            doctor.specialty = data["specialty"]
        if "crm" in data:
            doctor.crm = data["crm"]
        if "phone" in data:
            doctor.phone = data["phone"]
        return self.repo.update(doctor)
    
    def delete_doctor(self, doctor_id: int) -> bool:
        """Remove um médico"""
        return self.repo.delete(doctor_id) is not None