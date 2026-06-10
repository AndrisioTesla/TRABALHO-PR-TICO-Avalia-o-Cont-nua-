from repositories.user_repository import UserRepository
from utils.security import hash_password, verify_password
from utils.logger import log

class AuthService:
    def __init__(self):
        self.user_repo = UserRepository()
        self._current_user = None
    
    def login(self, username: str, password: str) -> dict:
        user = self.user_repo.get_by_username(username)
        if not user or not verify_password(password, user.password_hash):
            log.warning(f"Falha de login para {username}")
            raise ValueError("Usuário ou senha inválidos")
        if not user.is_active:
            raise ValueError("Usuário inativo")
        self._current_user = user
        log.info(f"Login bem-sucedido: {username}")
        return {"id": user.id, "username": user.username, "role": user.role}
    
    def logout(self) -> None:
        if self._current_user:
            log.info(f"Logout: {self._current_user.username}")
            self._current_user = None
    
    def get_current_user(self):
        return self._current_user
    
    def create_admin_if_not_exists(self):
        if not self.user_repo.get_by_username("admin"):
            admin = self.user_repo.model_class(
                username="admin",
                password_hash=hash_password("admin123"),
                role="admin",
                is_active=True
            )
            self.user_repo.add(admin)
            print("✅ Usuário admin criado (admin/admin123)")