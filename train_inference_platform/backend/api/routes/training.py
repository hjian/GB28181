"""
训练相关API路由
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog

from core.database import get_db
from models.training import TrainingJob, TrainingTask, TrainingStatus
from schemas.training import (
    TrainingJobCreate, TrainingJobUpdate, TrainingJobResponse,
    TrainingTaskResponse, TrainingJobListResponse
)
from services.training_service import TrainingService

logger = structlog.get_logger()
router = APIRouter()

@router.post("/jobs", response_model=TrainingJobResponse)
async def create_training_job(
    job_data: TrainingJobCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """创建训练任务"""
    try:
        training_service = TrainingService(db)
        job = await training_service.create_training_job(job_data, background_tasks)
        logger.info(f"创建训练任务成功: {job.id}")
        return job
    except Exception as e:
        logger.error(f"创建训练任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/jobs", response_model=TrainingJobListResponse)
async def list_training_jobs(
    skip: int = 0,
    limit: int = 100,
    status: Optional[TrainingStatus] = None,
    db: Session = Depends(get_db)
):
    """获取训练任务列表"""
    try:
        training_service = TrainingService(db)
        jobs, total = await training_service.list_training_jobs(skip, limit, status)
        return TrainingJobListResponse(
            jobs=jobs,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        logger.error(f"获取训练任务列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/jobs/{job_id}", response_model=TrainingJobResponse)
async def get_training_job(
    job_id: str,
    db: Session = Depends(get_db)
):
    """获取训练任务详情"""
    try:
        training_service = TrainingService(db)
        job = await training_service.get_training_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="训练任务不存在")
        return job
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取训练任务详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/jobs/{job_id}", response_model=TrainingJobResponse)
async def update_training_job(
    job_id: str,
    job_data: TrainingJobUpdate,
    db: Session = Depends(get_db)
):
    """更新训练任务"""
    try:
        training_service = TrainingService(db)
        job = await training_service.update_training_job(job_id, job_data)
        if not job:
            raise HTTPException(status_code=404, detail="训练任务不存在")
        return job
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新训练任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/jobs/{job_id}")
async def delete_training_job(
    job_id: str,
    db: Session = Depends(get_db)
):
    """删除训练任务"""
    try:
        training_service = TrainingService(db)
        success = await training_service.delete_training_job(job_id)
        if not success:
            raise HTTPException(status_code=404, detail="训练任务不存在")
        return {"message": "训练任务删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除训练任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/jobs/{job_id}/start")
async def start_training_job(
    job_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """启动训练任务"""
    try:
        training_service = TrainingService(db)
        success = await training_service.start_training_job(job_id, background_tasks)
        if not success:
            raise HTTPException(status_code=404, detail="训练任务不存在")
        return {"message": "训练任务启动成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"启动训练任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/jobs/{job_id}/stop")
async def stop_training_job(
    job_id: str,
    db: Session = Depends(get_db)
):
    """停止训练任务"""
    try:
        training_service = TrainingService(db)
        success = await training_service.stop_training_job(job_id)
        if not success:
            raise HTTPException(status_code=404, detail="训练任务不存在")
        return {"message": "训练任务停止成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"停止训练任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/jobs/{job_id}/tasks", response_model=List[TrainingTaskResponse])
async def get_training_tasks(
    job_id: str,
    db: Session = Depends(get_db)
):
    """获取训练子任务列表"""
    try:
        training_service = TrainingService(db)
        tasks = await training_service.get_training_tasks(job_id)
        return tasks
    except Exception as e:
        logger.error(f"获取训练子任务列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/jobs/{job_id}/logs")
async def get_training_logs(
    job_id: str,
    lines: int = 100,
    db: Session = Depends(get_db)
):
    """获取训练日志"""
    try:
        training_service = TrainingService(db)
        logs = await training_service.get_training_logs(job_id, lines)
        return {"logs": logs}
    except Exception as e:
        logger.error(f"获取训练日志失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/jobs/{job_id}/metrics")
async def get_training_metrics(
    job_id: str,
    db: Session = Depends(get_db)
):
    """获取训练指标"""
    try:
        training_service = TrainingService(db)
        metrics = await training_service.get_training_metrics(job_id)
        return metrics
    except Exception as e:
        logger.error(f"获取训练指标失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))