from services.patient_service import PatientService
from services.triage_service import TriageService
from services.appointment_service import AppointmentService
from datetime import datetime, timedelta

class DashboardService:
    def __init__(self):
        self.patient_service = PatientService()
        self.triage_service = TriageService()
        self.appointment_service = AppointmentService()
    
    def get_total_patients(self):
        return len(self.patient_service.get_all())
    
    def get_critical_patients_count(self):
        # Contar triagens com prioridade alta/emergência nos últimos 7 dias (ou total)
        critical = self.triage_service.get_critical_recent(days=30)
        return len(critical)
    
    def get_today_appointments_count(self):
        today = datetime.now().date()
        return self.appointment_service.get_count_by_date(today)
    
    def get_occupancy_rate(self, total_beds=100):
        # Exemplo: baseado em pacientes críticos (simulação)
        critical = self.get_critical_patients_count()
        # Cada crítico ocupa 1.5 leito em média
        occupancy = min(100, int(critical * 1.5) + 20)
        return min(occupancy, 100)
    
    def get_priority_distribution(self):
        return self.triage_service.get_priority_counts()
    
    def get_weekly_trend(self):
        return self.triage_service.get_daily_counts(days=7)
    
    def get_recent_alerts(self, limit=10):
        critical = self.triage_service.get_critical_recent(days=7)
        # Ordenar por data decrescente
        critical.sort(key=lambda x: x.created_at, reverse=True)
        return critical[:limit]