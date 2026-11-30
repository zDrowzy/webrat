import os, uuid
from datetime import datetime
from sqlalchemy import (create_engine, Column, Integer, String, Text,
                        DateTime, ForeignKey)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./webrat.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

_connect = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class AgentSession(Base):
    __tablename__ = "sessions"
    id = Column(String, primary_key=True, default=lambda: uuid.uuid4().hex)
    hostname = Column(String, default="")
    username = Column(String, default="")
    os_name = Column(String, default="")
    ip = Column(String, default="")
    meta = Column(Text, default="{}")
    created = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    tasks = relationship("Task", back_populates="session", cascade="all, delete-orphan")
    dumps = relationship("StealDump", back_populates="session", cascade="all, delete-orphan")
    keys = relationship("Keylog", back_populates="session", cascade="all, delete-orphan")


class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), index=True)
    type = Column(String, default="shell")
    cmd = Column(Text, default="")
    status = Column(String, default="pending")
    output = Column(Text, default="")
    exit_code = Column(Integer, default=None)
    created = Column(DateTime, default=datetime.utcnow)
    session = relationship("AgentSession", back_populates="tasks")


class StealDump(Base):
    __tablename__ = "steal"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), index=True)
    kind = Column(String, default="system")
    data = Column(Text, default="{}")
    created = Column(DateTime, default=datetime.utcnow)
    session = relationship("AgentSession", back_populates="dumps")


class Keylog(Base):
    __tablename__ = "keylog"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), index=True)
    text = Column(Text, default="")
    created = Column(DateTime, default=datetime.utcnow)
    session = relationship("AgentSession", back_populates="keys")

# <<WU modelos nuevos
class FileBlob(Base):
    __tablename__ = "files"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), index=True)
    name = Column(String, default="")
    path = Column(String, default="")
    size = Column(Integer, default=0)
    status = Column(String, default="pulling")
    created = Column(DateTime, default=datetime.utcnow)

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), index=True)
    kind = Column(String, default="info")
    text = Column(Text, default="")
    created = Column(DateTime, default=datetime.utcnow)
