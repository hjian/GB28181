"""
视频相关数据模型
"""

from sqlalchemy import Column, String, Text, Integer, Float, Boolean, JSON, DateTime
from .base import BaseModel
from enum import Enum

class StreamStatus(str, Enum):
    """流状态枚举"""
    CONNECTING = "connecting"
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    ERROR = "error"

class VideoFormat(str, Enum):
    """视频格式枚举"""
    MP4 = "mp4"
    AVI = "avi"
    MOV = "mov"
    MKV = "mkv"
    H264 = "h264"

class VideoStream(BaseModel):
    """视频流模型"""
    __tablename__ = "video_streams"
    
    name = Column(String(255), nullable=False, comment="流名称")
    description = Column(Text, comment="流描述")
    status = Column(String(50), default=StreamStatus.CONNECTING, comment="流状态")
    
    # GB28181配置
    device_id = Column(String(100), nullable=False, comment="设备ID")
    sip_id = Column(String(100), comment="SIP ID")
    ip_address = Column(String(45), nullable=False, comment="IP地址")
    port = Column(Integer, nullable=False, comment="端口")
    
    # 流信息
    stream_type = Column(String(50), default="real_time", comment="流类型")
    video_codec = Column(String(20), default="H264", comment="视频编码")
    audio_codec = Column(String(20), comment="音频编码")
    resolution = Column(String(20), comment="分辨率")
    frame_rate = Column(Integer, comment="帧率")
    bitrate = Column(Integer, comment="码率")
    
    # 连接信息
    connected_at = Column(DateTime, comment="连接时间")
    disconnected_at = Column(DateTime, comment="断开时间")
    last_heartbeat = Column(DateTime, comment="最后心跳时间")
    
    # 统计信息
    total_frames = Column(Integer, default=0, comment="总帧数")
    dropped_frames = Column(Integer, default=0, comment="丢帧数")
    error_count = Column(Integer, default=0, comment="错误次数")
    
    # 配置信息
    config = Column(JSON, comment="流配置")
    metadata = Column(JSON, comment="元数据")

class VideoFile(BaseModel):
    """视频文件模型"""
    __tablename__ = "video_files"
    
    filename = Column(String(255), nullable=False, comment="文件名")
    original_filename = Column(String(255), comment="原始文件名")
    file_path = Column(String(500), nullable=False, comment="文件路径")
    file_size = Column(Integer, comment="文件大小(字节)")
    
    # 视频信息
    format = Column(String(20), comment="视频格式")
    duration = Column(Float, comment="时长(秒)")
    resolution = Column(String(20), comment="分辨率")
    frame_rate = Column(Float, comment="帧率")
    bitrate = Column(Integer, comment="码率")
    
    # 编码信息
    video_codec = Column(String(20), comment="视频编码")
    audio_codec = Column(String(20), comment="音频编码")
    
    # 处理信息
    is_processed = Column(Boolean, default=False, comment="是否已处理")
    processing_status = Column(String(50), comment="处理状态")
    processing_result = Column(JSON, comment="处理结果")
    
    # 元数据
    metadata = Column(JSON, comment="文件元数据")
    tags = Column(JSON, comment="标签")
    
    # 关联信息
    stream_id = Column(String(36), comment="关联流ID")
    created_by = Column(String(100), comment="创建者")