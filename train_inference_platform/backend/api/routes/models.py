"""
模型管理API路由
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog

from core.database import get_db
from models.inference import Model, ModelStatus
from schemas.inference import ModelCreate, ModelResponse, ModelListResponse
from services.inference_service import InferenceService

logger = structlog.get_logger()
router = APIRouter()

@router.post("/", response_model=ModelResponse)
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

@router.get("/", response_model=ModelListResponse)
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

@router.get("/{model_id}", response_model=ModelResponse)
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

@router.put("/{model_id}", response_model=ModelResponse)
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

@router.delete("/{model_id}")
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

@router.post("/{model_id}/deploy")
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

@router.post("/{model_id}/undeploy")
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

@router.get("/{model_id}/performance")
async def get_model_performance(
    model_id: str,
    db: Session = Depends(get_db)
):
    """获取模型性能指标"""
    try:
        inference_service = InferenceService(db)
        model = await inference_service.get_model(model_id)
        if not model:
            raise HTTPException(status_code=404, detail="模型不存在")
        
        return {
            "model_id": model_id,
            "accuracy": model.accuracy,
            "inference_time_ms": model.inference_time_ms,
            "memory_usage_mb": model.memory_usage_mb,
            "size_mb": model.size_mb,
            "status": model.status
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取模型性能指标失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{model_id}/test")
async def test_model(
    model_id: str,
    test_data: dict,
    db: Session = Depends(get_db)
):
    """测试模型"""
    try:
        inference_service = InferenceService(db)
        model = await inference_service.get_model(model_id)
        if not model:
            raise HTTPException(status_code=404, detail="模型不存在")
        
        # 这里应该实现实际的模型测试逻辑
        # 暂时返回模拟结果
        return {
            "model_id": model_id,
            "test_result": "success",
            "accuracy": 0.95,
            "inference_time_ms": 50.0,
            "test_data_size": len(str(test_data))
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"测试模型失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))