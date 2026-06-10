from services.patient_service import PatientService

class PatientController:
    def __init__(self):
        self.service = PatientService()
    
    def add_patient(self, name, age, gender, phone, address):
        data = {"name": name, "age": age, "gender": gender, "phone": phone, "address": address}
        return self.service.create_patient(data)
    
    def list_patients(self):
        return self.service.get_all()