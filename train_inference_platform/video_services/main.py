"""
视频服务主程序
"""

import asyncio
import structlog
from fastapi import FastAPI
import redis

from core.config import settings
from core.logging_config import setup_logging
from services.video_processor import VideoProcessor
from services.gb28181_handler import GB28181Handler
from api.routes import video

# 设置日志
setup_logging()
logger = structlog.get_logger()

# 创建FastAPI应用
app = FastAPI(
    title="视频服务",
    description="GB28181视频流处理服务",
    version="1.0.0"
)

# 创建Redis连接
redis_client = redis.from_url(settings.REDIS_URL)

# 创建视频处理器
video_processor = VideoProcessor(redis_client)

# 创建GB28181处理器
gb28181_handler = GB28181Handler(redis_client)

# 注册路由
app.include_router(video.router, prefix="/api/v1/video", tags=["视频"])

@app.on_event("startup")
async def startup_event():
    """服务启动事件"""
    logger.info("视频服务启动中...")
    
    # 初始化视频处理器
    await video_processor.initialize()
    
    # 初始化GB28181处理器
    await gb28181_handler.initialize()
    
    logger.info("视频服务启动完成")

@app.on_event("shutdown")
async def shutdown_event():
    """服务关闭事件"""
    logger.info("视频服务关闭中...")
    
    # 清理资源
    await video_processor.cleanup()
    await gb28181_handler.cleanup()
    
    logger.info("视频服务关闭完成")

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "视频服务",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "video",
        "timestamp": "2024-01-01T00:00:00Z"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8003,
        reload=True,
        log_level="info"
    )