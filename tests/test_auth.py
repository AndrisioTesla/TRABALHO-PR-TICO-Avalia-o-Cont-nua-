import pytest
from services.auth_service import AuthService

def test_admin_login():
    auth = AuthService()
    # O admin deve ter sido criado no setup do sistema
    result = auth.login("admin", "admin123")
    assert result["username"] == "admin"