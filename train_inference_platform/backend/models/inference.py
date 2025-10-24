"""
推理相关数据模型
"""

from sqlalchemy import Column, String, Text, Integer, Float, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel
from enum import Enum

class InferenceStatus(str, Enum):
    """推理状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class ModelStatus(str, Enum):
    """模型状态枚举"""
    TRAINING = "training"
    READY = "ready"
    DEPLOYED = "deployed"
    DEPRECATED = "deprecated"

class Model(BaseModel):
    """模型信息模型"""
    __tablename__ = "models"
    
    name = Column(String(255), nullable=False, comment="模型名称")
    version = Column(String(50), nullable=False, comment="模型版本")
    description = Column(Text, comment="模型描述")
    status = Column(String(50), default=ModelStatus.READY, comment="模型状态")
    
    # 模型信息
    model_type = Column(String(100), nullable=False, comment="模型类型")
    framework = Column(String(50), nullable=False, comment="框架类型")
    input_shape = Column(JSON, comment="输入形状")
    output_shape = Column(JSON, comment="输出形状")
    
    # 文件信息
    model_path = Column(String(500), nullable=False, comment="模型文件路径")
    config_path = Column(String(500), comment="配置文件路径")
    size_mb = Column(Float, comment="模型大小(MB)")
    
    # 性能信息
    accuracy = Column(Float, comment="准确率")
    inference_time_ms = Column(Float, comment="推理时间(ms)")
    memory_usage_mb = Column(Float, comment="内存使用(MB)")
    
    # 元数据
    metadata = Column(JSON, comment="模型元数据")
    tags = Column(JSON, comment="标签")
    
    # 关联关系
    inference_jobs = relationship("InferenceJob", back_populates="model")

class InferenceJob(BaseModel):
    """推理任务模型"""
    __tablename__ = "inference_jobs"
    
    name = Column(String(255), nullable=False, comment="任务名称")
    description = Column(Text, comment="任务描述")
    status = Column(String(50), default=InferenceStatus.PENDING, comment="任务状态")
    
    # 模型信息
    model_id = Column(String(36), ForeignKey("models.id"), nullable=False)
    
    # 输入数据
    input_type = Column(String(50), nullable=False, comment="输入类型")
    input_data = Column(JSON, comment="输入数据")
    input_file_path = Column(String(500), comment="输入文件路径")
    
    # 推理配置
    batch_size = Column(Integer, default=1, comment="批处理大小")
    inference_config = Column(JSON, comment="推理配置")
    
    # 结果信息
    output_data = Column(JSON, comment="输出数据")
    output_file_path = Column(String(500), comment="输出文件路径")
    confidence = Column(Float, comment="置信度")
    
    # 性能信息
    processing_time_ms = Column(Float, comment="处理时间(ms)")
    memory_usage_mb = Column(Float, comment="内存使用(MB)")
    
    # 错误信息
    error_message = Column(Text, comment="错误信息")
    
    # 时间信息
    started_at = Column(DateTime, comment="开始时间")
    completed_at = Column(DateTime, comment="完成时间")
    
    # 关联关系
    model = relationship("Model", back_populates="inference_jobs")