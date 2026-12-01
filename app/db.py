from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = "sqlite:///./llm_gateway.db"

# FastAPI may use a session in a different thread than the one that created
# the connection, so SQLite's same-thread check must be turned off.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def create_db_and_tables() -> None:
    # Import models so their tables are registered on SQLModel.metadata
    # before create_all runs.
    from app import models  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session]:
    with Session(engine) as session:
        yield session
