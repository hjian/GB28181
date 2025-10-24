"""
推理相关API路由
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog

from core.database import get_db
from models.inference import InferenceJob, Model, InferenceStatus
from schemas.inference import (
    InferenceJobCreate, InferenceJobResponse, ModelCreate, ModelResponse,
    InferenceJobListResponse, ModelListResponse
)
from services.inference_service import InferenceService

logger = structlog.get_logger()
router = APIRouter()

@router.post("/jobs", response_model=InferenceJobResponse)
async def create_inference_job(
    job_data: InferenceJobCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """创建推理任务"""
    try:
        inference_service = InferenceService(db)
        job = await inference_service.create_inference_job(job_data, background_tasks)
        logger.info(f"创建推理任务成功: {job.id}")
        return job
    except Exception as e:
        logger.error(f"创建推理任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/jobs", response_model=InferenceJobListResponse)
async def list_inference_jobs(
    skip: int = 0,
    limit: int = 100,
    status: Optional[InferenceStatus] = None,
    db: Session = Depends(get_db)
):
    """获取推理任务列表"""
    try:
        inference_service = InferenceService(db)
        jobs, total = await inference_service.list_inference_jobs(skip, limit, status)
        return InferenceJobListResponse(
            jobs=jobs,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        logger.error(f"获取推理任务列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/jobs/{job_id}", response_model=InferenceJobResponse)
async def get_inference_job(
    job_id: str,
    db: Session = Depends(get_db)
):
    """获取推理任务详情"""
    try:
        inference_service = InferenceService(db)
        job = await inference_service.get_inference_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="推理任务不存在")
        return job
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取推理任务详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/jobs/{job_id}")
async def delete_inference_job(
    job_id: str,
    db: Session = Depends(get_db)
):
    """删除推理任务"""
    try:
        inference_service = InferenceService(db)
        success = await inference_service.delete_inference_job(job_id)
        if not success:
            raise HTTPException(status_code=404, detail="推理任务不存在")
        return {"message": "推理任务删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除推理任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/jobs/{job_id}/cancel")
async def cancel_inference_job(
    job_id: str,
    db: Session = Depends(get_db)
):
    """取消推理任务"""
    try:
        inference_service = InferenceService(db)
        success = await inference_service.cancel_inference_job(job_id)
        if not success:
            raise HTTPException(status_code=404, detail="推理任务不存在")
        return {"message": "推理任务取消成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"取消推理任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 模型管理API
@router.post("/models", response_model=ModelResponse)
async def create_model(
    model_data: ModelCreate,
    db: Session = Depends(get_db)
):
    """创建模型"""
    try:
        inference_service = InferenceService(db)
        model = await inference_service.create_model(model_data)
        logger.info(f"创建模型成功: {model.id}")
        return model
    except Exception as e:
        logger.error(f"创建模型失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models", response_model=ModelListResponse)
async def list_models(
    skip: int = 0,
    limit: int = 100,
    model_type: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取模型列表"""
    try:
        inference_service = InferenceService(db)
        models, total = await inference_service.list_models(skip, limit, model_type, status)
        return ModelListResponse(
            models=models,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        logger.error(f"获取模型列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models/{model_id}", response_model=ModelResponse)
async def get_model(
    model_id: str,
    db: Session = Depends(get_db)
):
    """获取模型详情"""
    try:
        inference_service = InferenceService(db)
        model = await inference_service.get_model(model_id)
        if not model:
            raise HTTPException(status_code=404, detail="模型不存在")
        return model
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取模型详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/models/{model_id}", response_model=ModelResponse)
async def update_model(
    model_id: str,
    model_data: ModelCreate,
    db: Session = Depends(get_db)
):
    """更新模型"""
    try:
        inference_service = InferenceService(db)
        model = await inference_service.update_model(model_id, model_data)
        if not model:
            raise HTTPException(status_code=404, detail="模型不存在")
        return model
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新模型失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/models/{model_id}")
async def delete_model(
    model_id: str,
    db: Session = Depends(get_db)
):
    """删除模型"""
    try:
        inference_service = InferenceService(db)
        success = await inference_service.delete_model(model_id)
        if not success:
            raise HTTPException(status_code=404, detail="模型不存在")
        return {"message": "模型删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除模型失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/models/{model_id}/deploy")
async def deploy_model(
    model_id: str,
    db: Session = Depends(get_db)
):
    """部署模型"""
    try:
        inference_service = InferenceService(db)
        success = await inference_service.deploy_model(model_id)
        if not success:
            raise HTTPException(status_code=404, detail="模型不存在")
        return {"message": "模型部署成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"部署模型失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/models/{model_id}/undeploy")
async def undeploy_model(
    model_id: str,
    db: Session = Depends(get_db)
):
    """取消部署模型"""
    try:
        inference_service = InferenceService(db)
        success = await inference_service.undeploy_model(model_id)
        if not success:
            raise HTTPException(status_code=404, detail="模型不存在")
        return {"message": "模型取消部署成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"取消部署模型失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))