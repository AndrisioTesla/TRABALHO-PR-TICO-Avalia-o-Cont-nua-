from services.patient_service import PatientService
from services.triage_service import TriageService
from services.appointment_service import AppointmentService
import pandas as pd
from datetime import datetime

class ReportService:
    def __init__(self):
        self.patient_service = PatientService()
        self.triage_service = TriageService()
        self.appointment_service = AppointmentService()
    
    def generate_patient_summary(self):
        patients = self.patient_service.get_all()
        data = [{
            "ID": p.id,
            "Nome": p.name,
            "Idade": p.age,
            "Gênero": p.gender,
            "Telefone": p.phone,
            "Data Cadastro": p.created_at
        } for p in patients]
        return pd.DataFrame(data)
    
    def generate_triage_report(self, days=30):
        from datetime import timedelta
        all_triages = self.triage_service.get_all()
        cutoff = datetime.now() - timedelta(days=days)
        filtered = [t for t in all_triages if t.created_at >= cutoff]
        data = [{
            "ID Triagem": t.id,
            "Paciente ID": t.patient_id,
            "Prioridade": t.priority,
            "Temperatura": t.fever,
            "Saturação": t.oxygen_sat,
            "Pressão": f"{t.systolic_bp}/{t.diastolic_bp}",
            "Frequência Cardíaca": t.heart_rate,
            "Dor": t.pain_level,
            "Data": t.created_at
        } for t in filtered]
        return pd.DataFrame(data)