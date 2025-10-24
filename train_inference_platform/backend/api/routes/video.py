"""
视频相关API路由
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog

from core.database import get_db
from models.video import VideoStream, VideoFile, StreamStatus
from schemas.video import (
    VideoStreamCreate, VideoStreamResponse, VideoFileResponse,
    VideoStreamListResponse, VideoFileListResponse
)
from services.video_service import VideoService

logger = structlog.get_logger()
router = APIRouter()

@router.post("/streams", response_model=VideoStreamResponse)
async def create_video_stream(
    stream_data: VideoStreamCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """创建视频流"""
    try:
        video_service = VideoService(db)
        stream = await video_service.create_video_stream(stream_data, background_tasks)
        logger.info(f"创建视频流成功: {stream.id}")
        return stream
    except Exception as e:
        logger.error(f"创建视频流失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/streams", response_model=VideoStreamListResponse)
async def list_video_streams(
    skip: int = 0,
    limit: int = 100,
    status: Optional[StreamStatus] = None,
    db: Session = Depends(get_db)
):
    """获取视频流列表"""
    try:
        video_service = VideoService(db)
        streams, total = await video_service.list_video_streams(skip, limit, status)
        return VideoStreamListResponse(
            streams=streams,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        logger.error(f"获取视频流列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/streams/{stream_id}", response_model=VideoStreamResponse)
async def get_video_stream(
    stream_id: str,
    db: Session = Depends(get_db)
):
    """获取视频流详情"""
    try:
        video_service = VideoService(db)
        stream = await video_service.get_video_stream(stream_id)
        if not stream:
            raise HTTPException(status_code=404, detail="视频流不存在")
        return stream
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取视频流详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/streams/{stream_id}/start")
async def start_video_stream(
    stream_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """启动视频流"""
    try:
        video_service = VideoService(db)
        success = await video_service.start_video_stream(stream_id, background_tasks)
        if not success:
            raise HTTPException(status_code=404, detail="视频流不存在")
        return {"message": "视频流启动成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"启动视频流失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/streams/{stream_id}/stop")
async def stop_video_stream(
    stream_id: str,
    db: Session = Depends(get_db)
):
    """停止视频流"""
    try:
        video_service = VideoService(db)
        success = await video_service.stop_video_stream(stream_id)
        if not success:
            raise HTTPException(status_code=404, detail="视频流不存在")
        return {"message": "视频流停止成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"停止视频流失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/streams/{stream_id}")
async def delete_video_stream(
    stream_id: str,
    db: Session = Depends(get_db)
):
    """删除视频流"""
    try:
        video_service = VideoService(db)
        success = await video_service.delete_video_stream(stream_id)
        if not success:
            raise HTTPException(status_code=404, detail="视频流不存在")
        return {"message": "视频流删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除视频流失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/files", response_model=VideoFileListResponse)
async def list_video_files(
    skip: int = 0,
    limit: int = 100,
    stream_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取视频文件列表"""
    try:
        video_service = VideoService(db)
        files, total = await video_service.list_video_files(skip, limit, stream_id)
        return VideoFileListResponse(
            files=files,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        logger.error(f"获取视频文件列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/files/{file_id}", response_model=VideoFileResponse)
async def get_video_file(
    file_id: str,
    db: Session = Depends(get_db)
):
    """获取视频文件详情"""
    try:
        video_service = VideoService(db)
        file = await video_service.get_video_file(file_id)
        if not file:
            raise HTTPException(status_code=404, detail="视频文件不存在")
        return file
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取视频文件详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/files/{file_id}/process")
async def process_video_file(
    file_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """处理视频文件"""
    try:
        video_service = VideoService(db)
        success = await video_service.process_video_file(file_id, background_tasks)
        if not success:
            raise HTTPException(status_code=404, detail="视频文件不存在")
        return {"message": "视频文件处理任务已启动"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"处理视频文件失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/files/{file_id}")
async def delete_video_file(
    file_id: str,
    db: Session = Depends(get_db)
):
    """删除视频文件"""
    try:
        video_service = VideoService(db)
        success = await video_service.delete_video_file(file_id)
        if not success:
            raise HTTPException(status_code=404, detail="视频文件不存在")
        return {"message": "视频文件删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除视频文件失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))