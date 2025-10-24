"""
训练相关Pydantic模式
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from models.training import TrainingStatus

class TrainingJobBase(BaseModel):
    """训练任务基础模式"""
    name: str = Field(..., description="任务名称")
    description: Optional[str] = Field(None, description="任务描述")
    model_type: str = Field(..., description="模型类型")
    model_config: Optional[Dict[str, Any]] = Field(None, description="模型配置")
    dataset_path: Optional[str] = Field(None, description="数据集路径")
    data_config: Optional[Dict[str, Any]] = Field(None, description="数据配置")
    training_config: Optional[Dict[str, Any]] = Field(None, description="训练配置")
    hyperparameters: Optional[Dict[str, Any]] = Field(None, description="超参数")

class TrainingJobCreate(TrainingJobBase):
    """创建训练任务模式"""
    pass

class TrainingJobUpdate(BaseModel):
    """更新训练任务模式"""
    name: Optional[str] = Field(None, description="任务名称")
    description: Optional[str] = Field(None, description="任务描述")
    status: Optional[TrainingStatus] = Field(None, description="任务状态")
    model_config: Optional[Dict[str, Any]] = Field(None, description="模型配置")
    data_config: Optional[Dict[str, Any]] = Field(None, description="数据配置")
    training_config: Optional[Dict[str, Any]] = Field(None, description="训练配置")
    hyperparameters: Optional[Dict[str, Any]] = Field(None, description="超参数")

class TrainingJobResponse(TrainingJobBase):
    """训练任务响应模式"""
    id: str
    status: TrainingStatus
    accuracy: Optional[float] = None
    loss: Optional[float] = None
    metrics: Optional[Dict[str, Any]] = None
    gpu_count: int = 0
    cpu_count: int = 1
    memory_gb: Optional[float] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    model_path: Optional[str] = None
    log_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TrainingTaskResponse(BaseModel):
    """训练子任务响应模式"""
    id: str
    job_id: str
    task_name: str
    task_type: str
    status: TrainingStatus
    config: Optional[Dict[str, Any]] = None
    worker_id: Optional[str] = None
    process_id: Optional[int] = None
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TrainingJobListResponse(BaseModel):
    """训练任务列表响应模式"""
    jobs: List[TrainingJobResponse]
    total: int
    skip: int
    limit: int

class TrainingMetricsResponse(BaseModel):
    """训练指标响应模式"""
    job_id: str
    accuracy: List[float] = Field(..., description="准确率历史")
    loss: List[float] = Field(..., description="损失值历史")
    learning_rate: List[float] = Field(..., description="学习率历史")
    epoch: List[int] = Field(..., description="轮次")
    timestamp: List[datetime] = Field(..., description="时间戳")
    custom_metrics: Optional[Dict[str, List[float]]] = Field(None, description="自定义指标")