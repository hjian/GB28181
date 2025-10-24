"""
日志配置
"""

import structlog
import logging
import sys
from pathlib import Path
from core.config import settings

def setup_logging():
    """设置日志配置"""
    
    # 创建日志目录
    log_dir = Path(settings.LOG_DIR)
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # 配置structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # 配置标准库日志
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.INFO,
    )
    
    # 设置文件处理器
    file_handler = logging.FileHandler(
        log_dir / "application.log",
        encoding="utf-8"
    )
    file_handler.setLevel(logging.INFO)
    
    # 添加处理器到根日志记录器
    root_logger = logging.getLogger()
    root_logger.addHandler(file_handler)