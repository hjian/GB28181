"""
推理服务
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
import structlog
import asyncio
import json
import os
import time

from models.inference import InferenceJob, Model, InferenceStatus, ModelStatus
from schemas.inference import InferenceJobCreate, ModelCreate
from core.config import settings

logger = structlog.get_logger()

class InferenceService:
    """推理服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def create_inference_job(
        self, 
        job_data: InferenceJobCreate, 
        background_tasks
    ) -> InferenceJob:
        """创建推理任务"""
        try:
            # 验证模型是否存在
            model = self.db.query(Model).filter(Model.id == job_data.model_id).first()
            if not model:
                raise ValueError("模型不存在")
            
            if model.status != ModelStatus.READY and model.status != ModelStatus.DEPLOYED:
                raise ValueError("模型状态不可用")
            
            # 创建推理任务记录
            job = InferenceJob(
                name=job_data.name,
                description=job_data.description,
                model_id=job_data.model_id,
                input_type=job_data.input_type,
                input_data=job_data.input_data,
                input_file_path=job_data.input_file_path,
                batch_size=job_data.batch_size,
                inference_config=job_data.inference_config,
                status=InferenceStatus.PENDING
            )
            
            self.db.add(job)
            self.db.commit()
            self.db.refresh(job)
            
            # 添加后台任务
            background_tasks.add_task(self._execute_inference_async, job.id)
            
            logger.info(f"推理任务创建成功: {job.id}")
            return job
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"创建推理任务失败: {e}")
            raise
    
    async def _execute_inference_async(self, job_id: str):
        """异步执行推理任务"""
        try:
            job = self.db.query(InferenceJob).filter(InferenceJob.id == job_id).first()
            if not job:
                logger.error(f"推理任务不存在: {job_id}")
                return
            
            # 更新任务状态
            job.status = InferenceStatus.RUNNING
            job.started_at = datetime.utcnow()
            self.db.commit()
            
            # 执行推理
            await self._simulate_inference(job)
            
        except Exception as e:
            logger.error(f"执行推理任务失败: {e}")
            # 更新任务状态为失败
            job = self.db.query(InferenceJob).filter(InferenceJob.id == job_id).first()
            if job:
                job.status = InferenceStatus.FAILED
                job.error_message = str(e)
                self.db.commit()
    
    async def _simulate_inference(self, job: InferenceJob):
        """模拟推理过程"""
        try:
            start_time = time.time()
            
            # 模拟推理处理时间
            await asyncio.sleep(0.1)
            
            # 生成模拟结果
            if job.input_type == "image":
                job.output_data = {
                    "predictions": [
                        {"class": "cat", "confidence": 0.95},
                        {"class": "dog", "confidence": 0.03},
                        {"class": "bird", "confidence": 0.02}
                    ],
                    "bboxes": [
                        {"x": 100, "y": 100, "width": 200, "height": 150, "confidence": 0.95}
                    ]
                }
            elif job.input_type == "text":
                job.output_data = {
                    "sentiment": "positive",
                    "confidence": 0.87,
                    "entities": [
                        {"text": "北京", "label": "LOC", "confidence": 0.95}
                    ]
                }
            else:
                job.output_data = {"result": "inference completed"}
            
            # 计算性能指标
            processing_time = (time.time() - start_time) * 1000  # 转换为毫秒
            job.processing_time_ms = processing_time
            job.memory_usage_mb = 512.0  # 模拟内存使用
            job.confidence = 0.95
            
            # 保存输出文件
            if job.input_file_path:
                output_filename = f"output_{job.id}.json"
                output_path = os.path.join(settings.UPLOAD_DIR, output_filename)
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(job.output_data, f, ensure_ascii=False, indent=2)
                
                job.output_file_path = output_path
            
            # 更新任务状态
            job.status = InferenceStatus.COMPLETED
            job.completed_at = datetime.utcnow()
            
            self.db.commit()
            logger.info(f"推理任务完成: {job.id}")
            
        except Exception as e:
            logger.error(f"推理过程失败: {e}")
            job.status = InferenceStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            self.db.commit()
    
    async def list_inference_jobs(
        self, 
        skip: int = 0, 
        limit: int = 100, 
        status: Optional[InferenceStatus] = None
    ) -> Tuple[List[InferenceJob], int]:
        """获取推理任务列表"""
        try:
            query = self.db.query(InferenceJob)
            
            if status:
                query = query.filter(InferenceJob.status == status)
            
            total = query.count()
            jobs = query.offset(skip).limit(limit).all()
            
            return jobs, total
            
        except Exception as e:
            logger.error(f"获取推理任务列表失败: {e}")
            raise
    
    async def get_inference_job(self, job_id: str) -> Optional[InferenceJob]:
        """获取推理任务详情"""
        try:
            return self.db.query(InferenceJob).filter(InferenceJob.id == job_id).first()
        except Exception as e:
            logger.error(f"获取推理任务详情失败: {e}")
            raise
    
    async def delete_inference_job(self, job_id: str) -> bool:
        """删除推理任务"""
        try:
            job = self.db.query(InferenceJob).filter(InferenceJob.id == job_id).first()
            if not job:
                return False
            
            # 如果任务正在运行，先取消
            if job.status == InferenceStatus.RUNNING:
                job.status = InferenceStatus.FAILED
                job.completed_at = datetime.utcnow()
                self.db.commit()
            
            self.db.delete(job)
            self.db.commit()
            
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"删除推理任务失败: {e}")
            raise
    
    async def cancel_inference_job(self, job_id: str) -> bool:
        """取消推理任务"""
        try:
            job = self.db.query(InferenceJob).filter(InferenceJob.id == job_id).first()
            if not job:
                return False
            
            if job.status == InferenceStatus.RUNNING:
                job.status = InferenceStatus.FAILED
                job.completed_at = datetime.utcnow()
                self.db.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"取消推理任务失败: {e}")
            raise
    
    # 模型管理方法
    async def create_model(self, model_data: ModelCreate) -> Model:
        """创建模型"""
        try:
            # 检查模型文件是否存在
            if not os.path.exists(model_data.model_path):
                raise ValueError("模型文件不存在")
            
            # 计算模型大小
            model_size = os.path.getsize(model_data.model_path) / (1024 * 1024)  # MB
            
            model = Model(
                name=model_data.name,
                version=model_data.version,
                description=model_data.description,
                model_type=model_data.model_type,
                framework=model_data.framework,
                input_shape=model_data.input_shape,
                output_shape=model_data.output_shape,
                model_path=model_data.model_path,
                config_path=model_data.config_path,
                size_mb=model_size,
                accuracy=model_data.accuracy,
                inference_time_ms=model_data.inference_time_ms,
                memory_usage_mb=model_data.memory_usage_mb,
                metadata=model_data.metadata,
                tags=model_data.tags,
                status=ModelStatus.READY
            )
            
            self.db.add(model)
            self.db.commit()
            self.db.refresh(model)
            
            logger.info(f"模型创建成功: {model.id}")
            return model
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"创建模型失败: {e}")
            raise
    
    async def list_models(
        self, 
        skip: int = 0, 
        limit: int = 100, 
        model_type: Optional[str] = None,
        status: Optional[str] = None
    ) -> Tuple[List[Model], int]:
        """获取模型列表"""
        try:
            query = self.db.query(Model)
            
            if model_type:
                query = query.filter(Model.model_type == model_type)
            
            if status:
                query = query.filter(Model.status == status)
            
            total = query.count()
            models = query.offset(skip).limit(limit).all()
            
            return models, total
            
        except Exception as e:
            logger.error(f"获取模型列表失败: {e}")
            raise
    
    async def get_model(self, model_id: str) -> Optional[Model]:
        """获取模型详情"""
        try:
            return self.db.query(Model).filter(Model.id == model_id).first()
        except Exception as e:
            logger.error(f"获取模型详情失败: {e}")
            raise
    
    async def update_model(self, model_id: str, model_data: ModelCreate) -> Optional[Model]:
        """更新模型"""
        try:
            model = self.db.query(Model).filter(Model.id == model_id).first()
            if not model:
                return None
            
            # 更新字段
            update_data = model_data.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(model, field, value)
            
            model.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(model)
            
            return model
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"更新模型失败: {e}")
            raise
    
    async def delete_model(self, model_id: str) -> bool:
        """删除模型"""
        try:
            model = self.db.query(Model).filter(Model.id == model_id).first()
            if not model:
                return False
            
            # 如果模型已部署，先取消部署
            if model.status == ModelStatus.DEPLOYED:
                model.status = ModelStatus.READY
                self.db.commit()
            
            self.db.delete(model)
            self.db.commit()
            
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"删除模型失败: {e}")
            raise
    
    async def deploy_model(self, model_id: str) -> bool:
        """部署模型"""
        try:
            model = self.db.query(Model).filter(Model.id == model_id).first()
            if not model:
                return False
            
            if model.status != ModelStatus.READY:
                return False
            
            # 这里应该实现实际的模型部署逻辑
            # 暂时只更新状态
            model.status = ModelStatus.DEPLOYED
            self.db.commit()
            
            logger.info(f"模型部署成功: {model_id}")
            return True
            
        except Exception as e:
            logger.error(f"部署模型失败: {e}")
            raise
    
    async def undeploy_model(self, model_id: str) -> bool:
        """取消部署模型"""
        try:
            model = self.db.query(Model).filter(Model.id == model_id).first()
            if not model:
                return False
            
            if model.status != ModelStatus.DEPLOYED:
                return False
            
            model.status = ModelStatus.READY
            self.db.commit()
            
            logger.info(f"模型取消部署成功: {model_id}")
            return True
            
        except Exception as e:
            logger.error(f"取消部署模型失败: {e}")
            raise