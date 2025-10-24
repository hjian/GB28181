"""
监控相关数据模型
"""

from sqlalchemy import Column, String, Text, Integer, Float, Boolean, JSON, DateTime
from .base import BaseModel
from enum import Enum

class LogLevel(str, Enum):
    """日志级别枚举"""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class SystemMetrics(BaseModel):
    """系统指标模型"""
    __tablename__ = "system_metrics"
    
    # 基本信息
    service_name = Column(String(100), nullable=False, comment="服务名称")
    hostname = Column(String(255), comment="主机名")
    timestamp = Column(DateTime, nullable=False, comment="时间戳")
    
    # CPU指标
    cpu_usage_percent = Column(Float, comment="CPU使用率(%)")
    cpu_count = Column(Integer, comment="CPU核心数")
    load_average = Column(JSON, comment="负载平均值")
    
    # 内存指标
    memory_total_gb = Column(Float, comment="总内存(GB)")
    memory_used_gb = Column(Float, comment="已用内存(GB)")
    memory_usage_percent = Column(Float, comment="内存使用率(%)")
    swap_total_gb = Column(Float, comment="总交换空间(GB)")
    swap_used_gb = Column(Float, comment="已用交换空间(GB)")
    
    # 磁盘指标
    disk_total_gb = Column(Float, comment="总磁盘空间(GB)")
    disk_used_gb = Column(Float, comment="已用磁盘空间(GB)")
    disk_usage_percent = Column(Float, comment="磁盘使用率(%)")
    disk_read_iops = Column(Integer, comment="磁盘读IOPS")
    disk_write_iops = Column(Integer, comment="磁盘写IOPS")
    
    # 网络指标
    network_rx_bytes = Column(Integer, comment="网络接收字节数")
    network_tx_bytes = Column(Integer, comment="网络发送字节数")
    network_rx_packets = Column(Integer, comment="网络接收包数")
    network_tx_packets = Column(Integer, comment="网络发送包数")
    
    # GPU指标
    gpu_count = Column(Integer, comment="GPU数量")
    gpu_usage_percent = Column(JSON, comment="GPU使用率(%)")
    gpu_memory_total_mb = Column(JSON, comment="GPU总内存(MB)")
    gpu_memory_used_mb = Column(JSON, comment="GPU已用内存(MB)")
    
    # 应用指标
    active_connections = Column(Integer, comment="活跃连接数")
    request_count = Column(Integer, comment="请求总数")
    error_count = Column(Integer, comment="错误总数")
    response_time_ms = Column(Float, comment="平均响应时间(ms)")
    
    # 自定义指标
    custom_metrics = Column(JSON, comment="自定义指标")

class LogEntry(BaseModel):
    """日志条目模型"""
    __tablename__ = "log_entries"
    
    # 基本信息
    level = Column(String(20), nullable=False, comment="日志级别")
    message = Column(Text, nullable=False, comment="日志消息")
    service_name = Column(String(100), comment="服务名称")
    module_name = Column(String(100), comment="模块名称")
    function_name = Column(String(100), comment="函数名称")
    line_number = Column(Integer, comment="行号")
    
    # 上下文信息
    user_id = Column(String(36), comment="用户ID")
    session_id = Column(String(100), comment="会话ID")
    request_id = Column(String(100), comment="请求ID")
    trace_id = Column(String(100), comment="链路追踪ID")
    
    # 异常信息
    exception_type = Column(String(100), comment="异常类型")
    exception_message = Column(Text, comment="异常消息")
    stack_trace = Column(Text, comment="堆栈跟踪")
    
    # 额外数据
    extra_data = Column(JSON, comment="额外数据")
    
    # 时间信息
    timestamp = Column(DateTime, nullable=False, comment="时间戳")
    
    # 索引字段
    indexed_fields = Column(JSON, comment="索引字段")