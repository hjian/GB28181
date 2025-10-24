"""
训推一体化平台 - 主应用入口
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import uvicorn
import structlog

from api.routes import training, inference, video, models, monitoring
from core.config import settings
from core.database import engine, Base
from core.logging_config import setup_logging

# 设置日志
setup_logging()
logger = structlog.get_logger()

# 创建FastAPI应用
app = FastAPI(
    title="训推一体化平台",
    description="基于GB28181的AI训练推理一体化平台",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

# 注册路由
app.include_router(training.router, prefix="/api/v1/training", tags=["训练"])
app.include_router(inference.router, prefix="/api/v1/inference", tags=["推理"])
app.include_router(video.router, prefix="/api/v1/video", tags=["视频"])
app.include_router(models.router, prefix="/api/v1/models", tags=["模型"])
app.include_router(monitoring.router, prefix="/api/v1/monitoring", tags=["监控"])

@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info("正在启动训推一体化平台...")
    
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表创建完成")
    
    # 初始化Redis连接
    # 初始化其他服务...
    
    logger.info("平台启动完成")

@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info("正在关闭训推一体化平台...")
    # 清理资源...

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "欢迎使用训推一体化平台",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )