from app.settings import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Базовый класс для всех ORM-моделей."""
    pass


class Database:
    """Обёртка над SQLAlchemy: создаёт engine и фабрику сессий."""

    def __init__(self, url: str | None = None):
        self.url = url or self._build_postgres_url()

        self.engine = create_engine(
            self.url,
            echo=settings.APP_DEBUG,
            future=True,
        )

        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
            future=True,
        )

    def _build_postgres_url(self) -> str:
        """Формирует корректный PostgreSQL DSN."""

        return (
            f"postgresql+psycopg2://"
            f"{settings.DB_USER}:"
            f"{settings.DB_PASS}@"
            f"{settings.DB_HOST}:"
            f"{settings.DB_PORT}/"
            f"{settings.DB_NAME}"
        )

    def get_session(self) -> Session:
        """Создаёт и возвращает новую сессию БД."""
        return self.SessionLocal()


db = Database()
