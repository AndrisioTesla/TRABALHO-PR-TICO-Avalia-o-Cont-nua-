from abc import ABC, abstractmethod
from typing import List, Optional

class RepositoryInterface(ABC):
    @abstractmethod
    def add(self, entity) -> None:
        pass
    
    @abstractmethod
    def get(self, id: int) -> Optional[object]:
        pass
    
    @abstractmethod
    def get_all(self) -> List[object]:
        pass
    
    @abstractmethod
    def update(self, entity) -> None:
        pass
    
    @abstractmethod
    def delete(self, id: int) -> None:
        pass