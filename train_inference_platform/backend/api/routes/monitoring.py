"""
监控相关API路由
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import structlog

from core.database import get_db
from models.monitoring import SystemMetrics, LogEntry, LogLevel
from schemas.monitoring import (
    SystemMetricsResponse, LogEntryResponse, SystemStatusResponse,
    MetricsListResponse, LogListResponse
)
from services.monitoring_service import MonitoringService

logger = structlog.get_logger()
router = APIRouter()

@router.get("/status", response_model=SystemStatusResponse)
async def get_system_status(db: Session = Depends(get_db)):
    """获取系统状态"""
    try:
        monitoring_service = MonitoringService(db)
        status = await monitoring_service.get_system_status()
        return status
    except Exception as e:
        logger.error(f"获取系统状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metrics", response_model=MetricsListResponse)
async def get_system_metrics(
    skip: int = 0,
    limit: int = 100,
    service_name: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """获取系统指标"""
    try:
        monitoring_service = MonitoringService(db)
        metrics, total = await monitoring_service.get_system_metrics(
            skip, limit, service_name, start_time, end_time
        )
        return MetricsListResponse(
            metrics=metrics,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        logger.error(f"获取系统指标失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metrics/latest", response_model=SystemMetricsResponse)
async def get_latest_metrics(
    service_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取最新系统指标"""
    try:
        monitoring_service = MonitoringService(db)
        metrics = await monitoring_service.get_latest_metrics(service_name)
        if not metrics:
            raise HTTPException(status_code=404, detail="未找到系统指标")
        return metrics
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取最新系统指标失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/logs", response_model=LogListResponse)
async def get_logs(
    skip: int = 0,
    limit: int = 100,
    level: Optional[LogLevel] = None,
    service_name: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取日志"""
    try:
        monitoring_service = MonitoringService(db)
        logs, total = await monitoring_service.get_logs(
            skip, limit, level, service_name, start_time, end_time, search
        )
        return LogListResponse(
            logs=logs,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        logger.error(f"获取日志失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/logs/{log_id}", response_model=LogEntryResponse)
async def get_log_detail(
    log_id: str,
    db: Session = Depends(get_db)
):
    """获取日志详情"""
    try:
        monitoring_service = MonitoringService(db)
        log = await monitoring_service.get_log_detail(log_id)
        if not log:
            raise HTTPException(status_code=404, detail="日志不存在")
        return log
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取日志详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """健康检查"""
    try:
        monitoring_service = MonitoringService(db)
        health = await monitoring_service.health_check()
        return health
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts")
async def get_alerts(
    skip: int = 0,
    limit: int = 100,
    severity: Optional[str] = None,
    resolved: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """获取告警信息"""
    try:
        monitoring_service = MonitoringService(db)
        alerts = await monitoring_service.get_alerts(skip, limit, severity, resolved)
        return alerts
    except Exception as e:
        logger.error(f"获取告警信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: str,
    db: Session = Depends(get_db)
):
    """解决告警"""
    try:
        monitoring_service = MonitoringService(db)
        success = await monitoring_service.resolve_alert(alert_id)
        if not success:
            raise HTTPException(status_code=404, detail="告警不存在")
        return {"message": "告警已解决"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"解决告警失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dashboard")
async def get_dashboard_data(
    time_range: str = Query("1h", description="时间范围: 1h, 6h, 24h, 7d"),
    db: Session = Depends(get_db)
):
    """获取仪表板数据"""
    try:
        monitoring_service = MonitoringService(db)
        dashboard_data = await monitoring_service.get_dashboard_data(time_range)
        return dashboard_data
    except Exception as e:
        logger.error(f"获取仪表板数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))