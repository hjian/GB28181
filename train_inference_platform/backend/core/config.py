"""
配置管理
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    """应用配置"""
    
    # 应用配置
    APP_NAME: str = "训推一体化平台"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # 数据库配置
    DATABASE_URL: str = "postgresql://admin:password123@localhost:5432/train_inference_platform"
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379"
    
    # 消息队列配置
    RABBITMQ_URL: str = "amqp://admin:password123@localhost:5672"
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 文件存储配置
    UPLOAD_DIR: str = "/app/uploads"
    MODEL_DIR: str = "/app/models"
    VIDEO_DIR: str = "/app/videos"
    LOG_DIR: str = "/app/logs"
    
    # 训练配置
    MAX_TRAINING_JOBS: int = 10
    TRAINING_TIMEOUT: int = 3600  # 1小时
    
    # 推理配置
    MAX_INFERENCE_WORKERS: int = 5
    INFERENCE_BATCH_SIZE: int = 32
    
    # 视频配置
    MAX_VIDEO_SIZE: int = 100 * 1024 * 1024  # 100MB
    SUPPORTED_VIDEO_FORMATS: List[str] = [".mp4", ".avi", ".mov", ".mkv"]
    
    # 监控配置
    PROMETHEUS_PORT: int = 9090
    GRAFANA_PORT: int = 3001
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# 创建全局配置实例
settings = Settings()