from abstract.abstract_repository import AbstractRepository
from models.appointment_model import Appointment

class AppointmentRepository(AbstractRepository):
    def __init__(self):
        super().__init__(Appointment)