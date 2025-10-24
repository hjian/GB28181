"""
推理相关Pydantic模式
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List, Union
from datetime import datetime
from models.inference import InferenceStatus, ModelStatus

class InferenceJobBase(BaseModel):
    """推理任务基础模式"""
    name: str = Field(..., description="任务名称")
    description: Optional[str] = Field(None, description="任务描述")
    model_id: str = Field(..., description="模型ID")
    input_type: str = Field(..., description="输入类型")
    input_data: Optional[Dict[str, Any]] = Field(None, description="输入数据")
    input_file_path: Optional[str] = Field(None, description="输入文件路径")
    batch_size: int = Field(1, description="批处理大小")
    inference_config: Optional[Dict[str, Any]] = Field(None, description="推理配置")

class InferenceJobCreate(InferenceJobBase):
    """创建推理任务模式"""
    pass

class InferenceJobResponse(InferenceJobBase):
    """推理任务响应模式"""
    id: str
    status: InferenceStatus
    output_data: Optional[Dict[str, Any]] = None
    output_file_path: Optional[str] = None
    confidence: Optional[float] = None
    processing_time_ms: Optional[float] = None
    memory_usage_mb: Optional[float] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class InferenceJobListResponse(BaseModel):
    """推理任务列表响应模式"""
    jobs: List[InferenceJobResponse]
    total: int
    skip: int
    limit: int

class ModelBase(BaseModel):
    """模型基础模式"""
    name: str = Field(..., description="模型名称")
    version: str = Field(..., description="模型版本")
    description: Optional[str] = Field(None, description="模型描述")
    model_type: str = Field(..., description="模型类型")
    framework: str = Field(..., description="框架类型")
    input_shape: Optional[Dict[str, Any]] = Field(None, description="输入形状")
    output_shape: Optional[Dict[str, Any]] = Field(None, description="输出形状")
    model_path: str = Field(..., description="模型文件路径")
    config_path: Optional[str] = Field(None, description="配置文件路径")
    size_mb: Optional[float] = Field(None, description="模型大小(MB)")
    accuracy: Optional[float] = Field(None, description="准确率")
    inference_time_ms: Optional[float] = Field(None, description="推理时间(ms)")
    memory_usage_mb: Optional[float] = Field(None, description="内存使用(MB)")
    metadata: Optional[Dict[str, Any]] = Field(None, description="模型元数据")
    tags: Optional[List[str]] = Field(None, description="标签")

class ModelCreate(ModelBase):
    """创建模型模式"""
    pass

class ModelResponse(ModelBase):
    """模型响应模式"""
    id: str
    status: ModelStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ModelListResponse(BaseModel):
    """模型列表响应模式"""
    models: List[ModelResponse]
    total: int
    skip: int
    limit: int

class InferenceRequest(BaseModel):
    """推理请求模式"""
    model_id: str = Field(..., description="模型ID")
    input_data: Union[Dict[str, Any], List[Any]] = Field(..., description="输入数据")
    batch_size: int = Field(1, description="批处理大小")
    config: Optional[Dict[str, Any]] = Field(None, description="推理配置")

class InferenceResponse(BaseModel):
    """推理响应模式"""
    job_id: str = Field(..., description="任务ID")
    output_data: Union[Dict[str, Any], List[Any]] = Field(..., description="输出数据")
    confidence: Optional[float] = Field(None, description="置信度")
    processing_time_ms: float = Field(..., description="处理时间(ms)")
    memory_usage_mb: float = Field(..., description="内存使用(MB)")