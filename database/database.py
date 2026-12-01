"""MongoDB (PyMongo), PostgreSQL and SQLite persistence."""

import logging
import threading
from urllib.parse import urlparse

from config import Config

logger = logging.getLogger(__name__)
_LOCK = threading.RLock()
_is_mongodb = Config.DB_URL.startswith(("mongodb://", "mongodb+srv://"))

if _is_mongodb:
    from pymongo import MongoClient

    _client = MongoClient(Config.DB_URL, serverSelectionTimeoutMS=10000)
    _db_name = urlparse(Config.DB_URL).path.lstrip("/").split("/", 1)[0]
    _db = _client[_db_name or Config.MONGO_DB_NAME]
    _captions = _db["captions"]
    _buttons = _db["buttons"]
    logger.info("Using MongoDB database: %s", _db.name)
else:
    from sqlalchemy import Integer, String, create_engine
    from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

    url = Config.DB_URL
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)

    options = {"pool_pre_ping": True}
    if url.startswith("sqlite:"):
        options["connect_args"] = {"check_same_thread": False}
    engine = create_engine(url, **options)

    class Base(DeclarativeBase):
        pass

    class Caption(Base):
        __tablename__ = "caption"
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        caption: Mapped[str] = mapped_column(String, nullable=False)

    class Button(Base):
        __tablename__ = "button"
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        button: Mapped[str] = mapped_column(String, nullable=False)

    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)


def _collection(kind):
    return _captions if kind == "caption" else _buttons


def _model(kind):
    return Caption if kind == "caption" else Button


async def _get(kind, channel_id):
    channel_id = int(channel_id)
    if _is_mongodb:
        doc = _collection(kind).find_one({"_id": channel_id})
        if doc is None:
            return None
        return type("DatabaseRecord", (), {"id": channel_id, kind: doc.get(kind)})()
    with Session() as session:
        return session.get(_model(kind), channel_id)


async def _set(kind, channel_id, value):
    channel_id = int(channel_id)
    if _is_mongodb:
        with _LOCK:
            _collection(kind).update_one(
                {"_id": channel_id}, {"$set": {kind: value}}, upsert=True
            )
        return
    with _LOCK, Session.begin() as session:
        model = _model(kind)
        record = session.get(model, channel_id)
        if record is None:
            record = model(id=channel_id)
            session.add(record)
        setattr(record, kind, value)


async def _delete(kind, channel_id):
    channel_id = int(channel_id)
    if _is_mongodb:
        with _LOCK:
            _collection(kind).delete_one({"_id": channel_id})
        return
    with _LOCK, Session.begin() as session:
        record = session.get(_model(kind), channel_id)
        if record is not None:
            session.delete(record)


async def update_caption(channel_id, caption):
    await _set("caption", channel_id, caption)


async def del_caption(channel_id):
    await _delete("caption", channel_id)


async def get_caption(channel_id):
    return await _get("caption", channel_id)


async def update_button(channel_id, button):
    await _set("button", channel_id, button)


async def del_button(channel_id):
    await _delete("button", channel_id)


async def get_button(channel_id):
    return await _get("button", channel_id)
