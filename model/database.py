from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from model.config import get_database_url

Base = declarative_base()

_engine: Engine | None = None
SessionLocal: sessionmaker | None = None


def _register_models() -> None:
    import model.admin_model  # noqa: F401
    import model.customer_model  # noqa: F401
    import model.product_model  # noqa: F401
    import model.purchase_model  # noqa: F401
    import model.recommendation_model  # noqa: F401


def create_engine_instance() -> Engine:
    return create_engine(
        get_database_url(),
        pool_pre_ping=True,
        pool_recycle=3600,
    )


def get_engine() -> Engine:
    global _engine, SessionLocal
    if _engine is None:
        _engine = create_engine_instance()
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    return _engine


def get_session() -> Session:
    """Return a new database session."""
    if SessionLocal is None:
        get_engine()
    return SessionLocal()


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed after use."""
    db = get_session()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all database tables defined by SQLAlchemy models."""
    _register_models()
    engine = get_engine()
    Base.metadata.create_all(bind=engine)


def reset_db() -> None:
    """Drop and recreate all application tables."""
    from model.logger import get_logger

    logger = get_logger("database")
    _register_models()
    engine = get_engine()
    logger.info("Dropping all database tables.")
    Base.metadata.drop_all(bind=engine)
    logger.info("Creating database tables.")
    Base.metadata.create_all(bind=engine)


def test_connection() -> bool:
    engine = get_engine()
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True
