from abstract.abstract_service import AbstractService
from repositories.appointment_repository import AppointmentRepository
from datetime import datetime, date

class AppointmentService(AbstractService):
    def __init__(self):
        repo = AppointmentRepository()
        super().__init__(repo)
        self.appointment_repo = repo
    
    def create_appointment(self, data: dict):
        if not data.get("patient_id") or not data.get("doctor_id"):
            raise ValueError("Paciente e médico são obrigatórios")
        return self.create(data)
    
    def get_by_patient(self, patient_id: int):
        all_appointments = self.get_all()
        return [a for a in all_appointments if a.patient_id == patient_id]
    
    def get_by_doctor(self, doctor_id: int):
        all_appointments = self.get_all()
        return [a for a in all_appointments if a.doctor_id == doctor_id]
    
    def get_by_date(self, target_date: date):
        all_appointments = self.get_all()
        return [a for a in all_appointments if a.date_time.date() == target_date]
    
    def get_count_by_date(self, target_date: date):
        return len(self.get_by_date(target_date))
    
    def get_upcoming(self, limit=10):
        all_appointments = self.get_all()
        now = datetime.now()
        upcoming = [a for a in all_appointments if a.date_time >= now]
        upcoming.sort(key=lambda x: x.date_time)
        return upcoming[:limit]