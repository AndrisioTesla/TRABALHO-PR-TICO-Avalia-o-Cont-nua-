from abc import ABC, abstractmethod

class ServiceInterface(ABC):
    @abstractmethod
    def create(self, data: dict) -> object:
        pass
    
    @abstractmethod
    def get_by_id(self, id: int) -> object:
        pass
    
    @abstractmethod
    def get_all(self) -> list:
        pass
    
    @abstractmethod
    def update(self, id: int, data: dict) -> object:
        pass
    
    @abstractmethod
    def delete(self, id: int) -> None:
        pass