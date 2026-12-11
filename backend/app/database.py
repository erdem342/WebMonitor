
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Путь к базе данных SQLite
DATABASE_URL = "sqlite:///./webmonitor.db"

# Создание подключения
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Фабрика сессий для работы с базой данных
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Базовый класс для моделей таблиц
Base = declarative_base()


# Получение сессии базы данных
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()