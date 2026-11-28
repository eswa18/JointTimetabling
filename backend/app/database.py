from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


_engine = None
_Session = None


def configure_database(database_url: str | None = None):
    global _engine, _Session
    url = database_url or "sqlite:///./timetable.db"
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    _engine = create_engine(url, connect_args=connect_args)
    _Session = sessionmaker(bind=_engine, expire_on_commit=False)
    from . import models  # noqa: F401

    Base.metadata.create_all(_engine)
    return _engine


def get_session():
    if _Session is None:
        configure_database()
    session = _Session()
    try:
        yield session
    finally:
        session.close()


@contextmanager
def session_scope():
    if _Session is None:
        configure_database()
    session = _Session()
    try:
        yield session
    finally:
        session.close()

