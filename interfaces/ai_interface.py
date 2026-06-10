from abc import ABC, abstractmethod

class AIInterface(ABC):
    @abstractmethod
    def predict_priority(self, features: dict) -> str:
        pass