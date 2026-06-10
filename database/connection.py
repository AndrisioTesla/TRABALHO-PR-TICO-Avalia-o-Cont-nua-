from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database/smartcare.db")

# Configuração do engine
engine = create_engine(
    DATABASE_URL,
    echo=False,          # Mude para True para ver SQL no console
    pool_size=5,
    max_overflow=10
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """Gerador de sessão para injeção de dependência"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()