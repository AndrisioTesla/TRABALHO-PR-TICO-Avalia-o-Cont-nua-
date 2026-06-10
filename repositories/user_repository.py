from abstract.abstract_repository import AbstractRepository
from models.user_model import User

class UserRepository(AbstractRepository):
    def __init__(self):
        super().__init__(User)
    
    def get_by_username(self, username: str):
        return self.db.query(User).filter(User.username == username).first()