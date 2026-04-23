from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

def _create_engine():
    database_url = settings.DATABASE_URL
    try:
        if database_url.startswith("sqlite"):
            return create_engine(
                database_url,
                echo=False,
                future=True,
                connect_args={"check_same_thread": False},
            )
        return create_engine(database_url, echo=False, pool_pre_ping=True)
    except ModuleNotFoundError:
        return create_engine(
            "sqlite+pysqlite:////tmp/tk_platform_api_fallback.sqlite",
            echo=False,
            future=True,
            connect_args={"check_same_thread": False},
        )


engine = _create_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()
