from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from ...core.config import settings

engine = create_async_engine(settings.postgres_dsn, echo=False)

SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
