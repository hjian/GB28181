"""
训练服务
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Tuple
from datetime import datetime
import structlog
import asyncio
import json
import os

from models.training import TrainingJob, TrainingTask, TrainingStatus
from schemas.training import TrainingJobCreate, TrainingJobUpdate
from core.config import settings

logger = structlog.get_logger()

class TrainingService:
    """训练服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def create_training_job(
        self, 
        job_data: TrainingJobCreate, 
        background_tasks
    ) -> TrainingJob:
        """创建训练任务"""
        try:
            # 创建训练任务记录
            job = TrainingJob(
                name=job_data.name,
                description=job_data.description,
                model_type=job_data.model_type,
                model_config=job_data.model_config,
                dataset_path=job_data.dataset_path,
                data_config=job_data.data_config,
                training_config=job_data.training_config,
                hyperparameters=job_data.hyperparameters,
                status=TrainingStatus.PENDING
            )
            
            self.db.add(job)
            self.db.commit()
            self.db.refresh(job)
            
            # 添加后台任务
            background_tasks.add_task(self._start_training_async, job.id)
            
            logger.info(f"训练任务创建成功: {job.id}")
            return job
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"创建训练任务失败: {e}")
            raise
    
    async def _start_training_async(self, job_id: str):
        """异步启动训练任务"""
        try:
            job = self.db.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if not job:
                logger.error(f"训练任务不存在: {job_id}")
                return
            
            # 更新任务状态
            job.status = TrainingStatus.RUNNING
            job.started_at = datetime.utcnow()
            self.db.commit()
            
            # 这里应该调用实际的训练服务
            # 暂时模拟训练过程
            await self._simulate_training(job)
            
        except Exception as e:
            logger.error(f"启动训练任务失败: {e}")
            # 更新任务状态为失败
            job = self.db.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if job:
                job.status = TrainingStatus.FAILED
                self.db.commit()
    
    async def _simulate_training(self, job: TrainingJob):
        """模拟训练过程"""
        try:
            # 模拟训练过程
            for epoch in range(1, 11):
                await asyncio.sleep(1)  # 模拟训练时间
                
                # 更新训练进度
                job.metrics = {
                    "epoch": epoch,
                    "accuracy": 0.5 + epoch * 0.05,
                    "loss": 1.0 - epoch * 0.08
                }
                self.db.commit()
                
                logger.info(f"训练进度: {job.id} - Epoch {epoch}/10")
            
            # 训练完成
            job.status = TrainingStatus.COMPLETED
            job.completed_at = datetime.utcnow()
            job.accuracy = 0.95
            job.loss = 0.05
            job.duration_seconds = int((job.completed_at - job.started_at).total_seconds())
            job.model_path = f"/app/models/{job.id}.pth"
            job.log_path = f"/app/logs/{job.id}.log"
            
            self.db.commit()
            logger.info(f"训练任务完成: {job.id}")
            
        except Exception as e:
            logger.error(f"训练过程失败: {e}")
            job.status = TrainingStatus.FAILED
            job.completed_at = datetime.utcnow()
            self.db.commit()
    
    async def list_training_jobs(
        self, 
        skip: int = 0, 
        limit: int = 100, 
        status: Optional[TrainingStatus] = None
    ) -> Tuple[List[TrainingJob], int]:
        """获取训练任务列表"""
        try:
            query = self.db.query(TrainingJob)
            
            if status:
                query = query.filter(TrainingJob.status == status)
            
            total = query.count()
            jobs = query.offset(skip).limit(limit).all()
            
            return jobs, total
            
        except Exception as e:
            logger.error(f"获取训练任务列表失败: {e}")
            raise
    
    async def get_training_job(self, job_id: str) -> Optional[TrainingJob]:
        """获取训练任务详情"""
        try:
            return self.db.query(TrainingJob).filter(TrainingJob.id == job_id).first()
        except Exception as e:
            logger.error(f"获取训练任务详情失败: {e}")
            raise
    
    async def update_training_job(
        self, 
        job_id: str, 
        job_data: TrainingJobUpdate
    ) -> Optional[TrainingJob]:
        """更新训练任务"""
        try:
            job = self.db.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if not job:
                return None
            
            # 更新字段
            update_data = job_data.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(job, field, value)
            
            job.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(job)
            
            return job
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"更新训练任务失败: {e}")
            raise
    
    async def delete_training_job(self, job_id: str) -> bool:
        """删除训练任务"""
        try:
            job = self.db.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if not job:
                return False
            
            # 如果任务正在运行，先停止
            if job.status == TrainingStatus.RUNNING:
                job.status = TrainingStatus.CANCELLED
                self.db.commit()
            
            self.db.delete(job)
            self.db.commit()
            
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"删除训练任务失败: {e}")
            raise
    
    async def start_training_job(self, job_id: str, background_tasks) -> bool:
        """启动训练任务"""
        try:
            job = self.db.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if not job:
                return False
            
            if job.status != TrainingStatus.PENDING:
                return False
            
            # 添加后台任务
            background_tasks.add_task(self._start_training_async, job_id)
            
            return True
            
        except Exception as e:
            logger.error(f"启动训练任务失败: {e}")
            raise
    
    async def stop_training_job(self, job_id: str) -> bool:
        """停止训练任务"""
        try:
            job = self.db.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if not job:
                return False
            
            if job.status == TrainingStatus.RUNNING:
                job.status = TrainingStatus.CANCELLED
                job.completed_at = datetime.utcnow()
                self.db.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"停止训练任务失败: {e}")
            raise
    
    async def get_training_tasks(self, job_id: str) -> List[TrainingTask]:
        """获取训练子任务列表"""
        try:
            return self.db.query(TrainingTask).filter(TrainingTask.job_id == job_id).all()
        except Exception as e:
            logger.error(f"获取训练子任务列表失败: {e}")
            raise
    
    async def get_training_logs(self, job_id: str, lines: int = 100) -> List[str]:
        """获取训练日志"""
        try:
            job = self.db.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if not job or not job.log_path:
                return []
            
            if os.path.exists(job.log_path):
                with open(job.log_path, 'r', encoding='utf-8') as f:
                    log_lines = f.readlines()
                    return log_lines[-lines:] if len(log_lines) > lines else log_lines
            
            return []
            
        except Exception as e:
            logger.error(f"获取训练日志失败: {e}")
            raise
    
    async def get_training_metrics(self, job_id: str) -> dict:
        """获取训练指标"""
        try:
            job = self.db.query(TrainingJob).filter(TrainingJob.id == job_id).first()
            if not job:
                return {}
            
            return {
                "job_id": job_id,
                "accuracy": job.accuracy,
                "loss": job.loss,
                "metrics": job.metrics,
                "status": job.status,
                "duration_seconds": job.duration_seconds,
                "gpu_count": job.gpu_count,
                "memory_gb": job.memory_gb
            }
            
        except Exception as e:
            logger.error(f"获取训练指标失败: {e}")
            raise