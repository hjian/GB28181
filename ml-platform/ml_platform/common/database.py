"""Database models and utilities."""

from datetime import datetime
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, JSON, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import enum

Base = declarative_base()


class JobStatus(enum.Enum):
    """Training job status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TrainingJob(Base):
    """Training job model."""
    __tablename__ = "training_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(64), unique=True, index=True, nullable=False)
    model_type = Column(String(128), nullable=False)
    dataset = Column(String(256), nullable=False)
    status = Column(Enum(JobStatus), default=JobStatus.PENDING)
    hyperparameters = Column(JSON)
    metrics = Column(JSON)
    model_path = Column(String(512))
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    error_message = Column(String(1024))


class ModelVersion(Base):
    """Model version model."""
    __tablename__ = "model_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(128), nullable=False, index=True)
    version = Column(String(32), nullable=False)
    model_type = Column(String(128))
    framework = Column(String(64))
    model_path = Column(String(512), nullable=False)
    onnx_path = Column(String(512))
    metrics = Column(JSON)
    metadata = Column(JSON)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String(128))


class InferenceLog(Base):
    """Inference request log model."""
    __tablename__ = "inference_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String(64), unique=True, index=True)
    model_name = Column(String(128), nullable=False)
    model_version = Column(String(32))
    latency_ms = Column(Float)
    batch_size = Column(Integer)
    input_shape = Column(String(256))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    status = Column(String(32))
    error_message = Column(String(1024))


class DatabaseManager:
    """Database connection manager."""
    
    def __init__(self, database_url: str):
        """
        Initialize database manager.
        
        Args:
            database_url: SQLAlchemy database URL
        """
        self.engine = create_engine(database_url, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        """Create all database tables."""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self) -> Session:
        """Get a new database session."""
        return self.SessionLocal()
    
    def drop_tables(self):
        """Drop all database tables (use with caution!)."""
        Base.metadata.drop_all(bind=self.engine)


def get_db_manager(database_url: str) -> DatabaseManager:
    """
    Get database manager instance.
    
    Args:
        database_url: SQLAlchemy database URL
    
    Returns:
        DatabaseManager instance
    """
    return DatabaseManager(database_url)
