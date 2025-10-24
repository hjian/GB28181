"""
训练服务配置
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    """训练服务配置"""
    
    # 服务配置
    SERVICE_NAME: str = "training_service"
    HOST: str = "0.0.0.0"
    PORT: int = 8001
    
    # 数据库配置
    DATABASE_URL: str = "postgresql://admin:password123@localhost:5432/train_inference_platform"
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379"
    
    # 消息队列配置
    RABBITMQ_URL: str = "amqp://admin:password123@localhost:5672"
    
    # 文件存储配置
    MODEL_DIR: str = "/app/models"
    DATA_DIR: str = "/app/data"
    LOG_DIR: str = "/app/logs"
    
    # 训练配置
    MAX_WORKERS: int = 4
    DEFAULT_GPU_COUNT: int = 1
    DEFAULT_CPU_COUNT: int = 2
    DEFAULT_MEMORY_GB: int = 8
    
    # 模型配置
    SUPPORTED_FRAMEWORKS: List[str] = ["pytorch", "tensorflow", "sklearn", "onnx"]
    SUPPORTED_MODEL_TYPES: List[str] = ["classification", "detection", "segmentation", "nlp"]
    
    # 监控配置
    ENABLE_WANDB: bool = False
    WANDB_PROJECT: str = "train-inference-platform"
    ENABLE_TENSORBOARD: bool = True
    TENSORBOARD_LOG_DIR: str = "/app/logs/tensorboard"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# 创建全局配置实例
settings = Settings()