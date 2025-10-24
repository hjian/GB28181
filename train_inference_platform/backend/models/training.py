"""
训练相关数据模型
"""

from sqlalchemy import Column, String, Text, Integer, Float, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from .base import BaseModel
from enum import Enum

class TrainingStatus(str, Enum):
    """训练状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TrainingJob(BaseModel):
    """训练任务模型"""
    __tablename__ = "training_jobs"
    
    name = Column(String(255), nullable=False, comment="任务名称")
    description = Column(Text, comment="任务描述")
    status = Column(String(50), default=TrainingStatus.PENDING, comment="任务状态")
    
    # 模型配置
    model_type = Column(String(100), nullable=False, comment="模型类型")
    model_config = Column(JSON, comment="模型配置参数")
    
    # 数据配置
    dataset_path = Column(String(500), comment="数据集路径")
    data_config = Column(JSON, comment="数据配置参数")
    
    # 训练配置
    training_config = Column(JSON, comment="训练配置参数")
    hyperparameters = Column(JSON, comment="超参数")
    
    # 训练结果
    accuracy = Column(Float, comment="准确率")
    loss = Column(Float, comment="损失值")
    metrics = Column(JSON, comment="其他指标")
    
    # 资源信息
    gpu_count = Column(Integer, default=0, comment="GPU数量")
    cpu_count = Column(Integer, default=1, comment="CPU数量")
    memory_gb = Column(Float, comment="内存使用(GB)")
    
    # 时间信息
    started_at = Column(DateTime, comment="开始时间")
    completed_at = Column(DateTime, comment="完成时间")
    duration_seconds = Column(Integer, comment="训练时长(秒)")
    
    # 输出路径
    model_path = Column(String(500), comment="模型保存路径")
    log_path = Column(String(500), comment="日志文件路径")
    
    # 关联关系
    tasks = relationship("TrainingTask", back_populates="job", cascade="all, delete-orphan")

class TrainingTask(BaseModel):
    """训练子任务模型"""
    __tablename__ = "training_tasks"
    
    job_id = Column(String(36), ForeignKey("training_jobs.id"), nullable=False)
    task_name = Column(String(255), nullable=False, comment="子任务名称")
    task_type = Column(String(100), nullable=False, comment="任务类型")
    status = Column(String(50), default=TrainingStatus.PENDING, comment="任务状态")
    
    # 任务配置
    config = Column(JSON, comment="任务配置")
    
    # 执行信息
    worker_id = Column(String(100), comment="执行节点ID")
    process_id = Column(Integer, comment="进程ID")
    
    # 结果信息
    result = Column(JSON, comment="任务结果")
    error_message = Column(Text, comment="错误信息")
    
    # 时间信息
    started_at = Column(DateTime, comment="开始时间")
    completed_at = Column(DateTime, comment="完成时间")
    
    # 关联关系
    job = relationship("TrainingJob", back_populates="tasks")