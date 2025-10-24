"""
基础数据模型
"""

from sqlalchemy import Column, Integer, DateTime, String
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()

class TimestampMixin:
    """时间戳混入类"""
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class UUIDMixin:
    """UUID混入类"""
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

class BaseModel(Base, UUIDMixin, TimestampMixin):
    """基础模型类"""
    __abstract__ = True