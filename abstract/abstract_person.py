from abc import ABC, abstractmethod

class AbstractPerson(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @abstractmethod
    def get_info(self) -> dict:
        pass