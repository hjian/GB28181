"""
推理服务主程序
"""

import asyncio
import structlog
from fastapi import FastAPI
import redis

from core.config import settings
from core.logging_config import setup_logging
from services.inference_engine import InferenceEngine
from api.routes import inference

# 设置日志
setup_logging()
logger = structlog.get_logger()

# 创建FastAPI应用
app = FastAPI(
    title="推理服务",
    description="模型推理服务",
    version="1.0.0"
)

# 创建Redis连接
redis_client = redis.from_url(settings.REDIS_URL)

# 创建推理引擎
inference_engine = InferenceEngine(redis_client)

# 注册路由
app.include_router(inference.router, prefix="/api/v1/inference", tags=["推理"])

@app.on_event("startup")
async def startup_event():
    """服务启动事件"""
    logger.info("推理服务启动中...")
    
    # 初始化推理引擎
    await inference_engine.initialize()
    
    logger.info("推理服务启动完成")

@app.on_event("shutdown")
async def shutdown_event():
    """服务关闭事件"""
    logger.info("推理服务关闭中...")
    
    # 清理资源
    await inference_engine.cleanup()
    
    logger.info("推理服务关闭完成")

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "推理服务",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "inference",
        "timestamp": "2024-01-01T00:00:00Z"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,
        reload=True,
        log_level="info"
    )