from interfaces.repository_interface import RepositoryInterface
from database.connection import SessionLocal

class AbstractRepository(RepositoryInterface):
    def __init__(self, model_class):
        self.model_class = model_class
        self.db = SessionLocal()
    
    def add(self, entity):
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity
    
    def get(self, id):
        return self.db.query(self.model_class).filter(self.model_class.id == id).first()
    
    def get_all(self):
        return self.db.query(self.model_class).all()
    
    def update(self, entity):
        self.db.merge(entity)
        self.db.commit()
        return entity
    
    def delete(self, id):
        entity = self.get(id)
        if entity:
            self.db.delete(entity)
            self.db.commit()
        return entity
    
    def __del__(self):
        self.db.close()