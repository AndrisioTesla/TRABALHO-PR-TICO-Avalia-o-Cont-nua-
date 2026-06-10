from abstract.abstract_repository import AbstractRepository
from models.doctor_model import Doctor

class DoctorRepository(AbstractRepository):
    def __init__(self):
        super().__init__(Doctor)