from abstract.abstract_repository import AbstractRepository
from models.triage_model import Triage

class TriageRepository(AbstractRepository):
    def __init__(self):
        super().__init__(Triage)