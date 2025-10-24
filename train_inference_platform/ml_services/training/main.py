"""
训练服务主程序
"""

import asyncio
import structlog
from fastapi import FastAPI, BackgroundTasks
from celery import Celery
import redis

from core.config import settings
from core.logging_config import setup_logging
from services.training_worker import TrainingWorker
from api.routes import training

# 设置日志
setup_logging()
logger = structlog.get_logger()

# 创建FastAPI应用
app = FastAPI(
    title="训练服务",
    description="模型训练服务",
    version="1.0.0"
)

# 创建Celery应用
celery_app = Celery(
    "training_service",
    broker=settings.RABBITMQ_URL,
    backend=settings.REDIS_URL
)

# 创建Redis连接
redis_client = redis.from_url(settings.REDIS_URL)

# 创建训练工作器
training_worker = TrainingWorker(celery_app, redis_client)

# 注册路由
app.include_router(training.router, prefix="/api/v1/training", tags=["训练"])

@app.on_event("startup")
async def startup_event():
    """服务启动事件"""
    logger.info("训练服务启动中...")
    
    # 初始化训练工作器
    await training_worker.initialize()
    
    logger.info("训练服务启动完成")

@app.on_event("shutdown")
async def shutdown_event():
    """服务关闭事件"""
    logger.info("训练服务关闭中...")
    
    # 清理资源
    await training_worker.cleanup()
    
    logger.info("训练服务关闭完成")

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "训练服务",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "training",
        "timestamp": "2024-01-01T00:00:00Z"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )