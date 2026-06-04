# omnirag/utils/logger.py
import logging
import sys
from pathlib import Path


def setup_logger(name: str = "omnirag", level: str = "INFO") -> logging.Logger:
    """创建日志器"""
    logger = logging.getLogger(name)

    # 避免重复添加handler
    if logger.handlers:
        return logger

    logger.setLevel(getattr(logging, level.upper()))

    # 控制台输出
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)-7s | %(message)s',
        datefmt='%H:%M:%S'
    ))
    logger.addHandler(handler)

    return logger


# 全局logger实例
logger = setup_logger()