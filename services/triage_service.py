from repositories.triage_repository import TriageRepository
from ai.prediction.predict_triage import TriagePredictor
from datetime import datetime
from services.patient_service import PatientService

class TriageService:
    def __init__(self):
        self.triage_repo = TriageRepository()
        self.predictor = TriagePredictor()
        self.patient_service = PatientService()
    
    def create_triage(self, data: dict):
        # Extrair features para IA
        features = {
            "age": data.get("age"),
            "fever": data.get("fever"),
            "oxygen_sat": data.get("oxygen_sat"),
            "systolic_bp": data.get("systolic_bp"),
            "diastolic_bp": data.get("diastolic_bp"),
            "heart_rate": data.get("heart_rate"),
            "pain_level": data.get("pain_level")
        }
        # Obter idade do paciente se não for fornecida
        if features["age"] is None and data.get("patient_id"):
            patient = self.patient_service.get_by_id(data["patient_id"])
            if patient:
                features["age"] = patient.age
        # Prever prioridade
        priority = self.predictor.predict(features)
        data["priority"] = priority
        data["created_at"] = datetime.now()
        return self.triage_repo.add(self.triage_repo.model_class(**data))
    
    def get_all(self):
        return self.triage_repo.get_all()
    
    def get_by_id(self, triage_id):
        return self.triage_repo.get(triage_id)
    
    def get_critical_recent(self, days=7):
        from datetime import timedelta
        all_triages = self.get_all()
        cutoff = datetime.now() - timedelta(days=days)
        return [t for t in all_triages if t.priority in ['Emergência', 'Urgente'] and t.created_at >= cutoff]
    
    def get_priority_counts(self):
        all_triages = self.get_all()
        counts = {"Normal": 0, "Urgente": 0, "Emergência": 0}
        for t in all_triages:
            if t.priority in counts:
                counts[t.priority] += 1
        return counts
    
    def get_daily_counts(self, days=7):
        from datetime import timedelta
        all_triages = self.get_all()
        result = []
        for i in range(days-1, -1, -1):
            day = datetime.now() - timedelta(days=i)
            count = sum(1 for t in all_triages if t.created_at.date() == day.date())
            result.append(count)
        return result

    def get_recent(self, days=30):
        """Retorna triagens dos últimos `days` dias, ordenadas por data decrescente."""
        from datetime import timedelta
        all_triages = self.get_all()
        cutoff = datetime.now() - timedelta(days=days)
        recent = [t for t in all_triages if t.created_at and t.created_at >= cutoff]
        # ordenar do mais recente para o mais antigo
        recent.sort(key=lambda x: x.created_at, reverse=True)
        return recent