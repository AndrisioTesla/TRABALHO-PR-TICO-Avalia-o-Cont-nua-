from interfaces.service_interface import ServiceInterface

class AbstractService(ServiceInterface):
    def __init__(self, repository):
        self.repository = repository
    
    def create(self, data: dict):
        entity = self.repository.model_class(**data)
        return self.repository.add(entity)
    
    def get_by_id(self, id: int):
        return self.repository.get(id)
    
    def get_all(self):
        return self.repository.get_all()
    
    def update(self, id: int, data: dict):
        entity = self.repository.get(id)
        if entity:
            for key, value in data.items():
                setattr(entity, key, value)
            return self.repository.update(entity)
        return None
    
    def delete(self, id: int):
        return self.repository.delete(id)