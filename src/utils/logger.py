#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志工具类
使用loguru记录日志，并将日志保存到数据库
"""

import os

from loguru import logger as loguru_logger

from src.database.db_manager import DatabaseManager


class Logger:
    """
    日志工具类
    使用loguru记录日志，并将日志保存到数据库
    """
    
    def __init__(self):
        """
        初始化日志工具
        """
        # 配置loguru日志
        self._configure_loguru()
        
        # 获取数据库管理器实例
        self.db_manager = DatabaseManager.get_instance()
    
    def _configure_loguru(self):
        """
        配置loguru日志
        """
        # 创建logs目录（使用当前工作目录）
        log_dir = os.path.join(os.getcwd(), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        # 配置loguru
        loguru_logger.remove()  # 移除默认配置
        
        # 添加文件日志
        loguru_logger.add(
            os.path.join(log_dir, 'app.log'),
            rotation="10 MB",  # 日志文件大小超过10MB时自动旋转
            retention="7 days",  # 保留7天的日志
            compression="zip",  # 压缩旧日志
            level="INFO",  # 日志级别
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"  # 日志格式
        )
        
        # 添加控制台日志
        loguru_logger.add(
            sink=lambda msg: print(msg, end=""),
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss} | <level>{level}</level> | {message}"
        )
    
    def _log_to_file(self, level, log_type, message):
        """
        仅将日志记录到文件
        
        Args:
            level: 日志级别
            log_type: 日志类型
            message: 日志消息
        """
        if level == "INFO":
            loguru_logger.info(f"[{log_type}] {message}")
        elif level == "WARNING":
            loguru_logger.warning(f"[{log_type}] {message}")
        elif level == "ERROR":
            loguru_logger.error(f"[{log_type}] {message}")
        elif level == "DEBUG":
            loguru_logger.debug(f"[{log_type}] {message}")
    
    def info(self, log_type, message, details=None):
        """
        记录INFO级别的日志（仅保存到文件）
        
        Args:
            log_type: 日志类型
            message: 日志消息
            details: 日志详情（未使用，保持接口兼容）
        """
        self._log_to_file("INFO", log_type, message)
    
    def info_db(self, log_type, message, details=None):
        """
        记录INFO级别的日志（保存到数据库和文件）
        
        Args:
            log_type: 日志类型
            message: 日志消息
            details: 日志详情
        """
        self._log_to_file("INFO", log_type, message)
        self._save_to_database(log_type, message, "INFO", details)
    
    def warning(self, log_type, message, details=None):
        """
        记录WARNING级别的日志（仅保存到文件）
        
        Args:
            log_type: 日志类型
            message: 日志消息
            details: 日志详情（未使用，保持接口兼容）
        """
        self._log_to_file("WARNING", log_type, message)
    
    def warning_db(self, log_type, message, details=None):
        """
        记录WARNING级别的日志（保存到数据库和文件）
        
        Args:
            log_type: 日志类型
            message: 日志消息
            details: 日志详情
        """
        self._log_to_file("WARNING", log_type, message)
        self._save_to_database(log_type, message, "WARNING", details)
    
    def error(self, log_type, message, details=None):
        """
        记录ERROR级别的日志（仅保存到文件）
        
        Args:
            log_type: 日志类型
            message: 日志消息
            details: 日志详情（未使用，保持接口兼容）
        """
        self._log_to_file("ERROR", log_type, message)
    
    def error_db(self, log_type, message, details=None):
        """
        记录ERROR级别的日志（保存到数据库和文件）
        
        Args:
            log_type: 日志类型
            message: 日志消息
            details: 日志详情
        """
        self._log_to_file("ERROR", log_type, message)
        self._save_to_database(log_type, message, "ERROR", details)
    
    def debug(self, log_type, message, details=None):
        """
        记录DEBUG级别的日志（仅保存到文件）
        
        Args:
            log_type: 日志类型
            message: 日志消息
            details: 日志详情（未使用，保持接口兼容）
        """
        self._log_to_file("DEBUG", log_type, message)
    
    def debug_db(self, log_type, message, details=None):
        """
        记录DEBUG级别的日志（保存到数据库和文件）
        
        Args:
            log_type: 日志类型
            message: 日志消息
            details: 日志详情
        """
        self._log_to_file("DEBUG", log_type, message)
        self._save_to_database(log_type, message, "DEBUG", details)
    
    def _save_to_database(self, log_type, message, level, details):
        """
        将日志保存到数据库
        
        Args:
            log_type: 日志类型
            message: 日志消息
            level: 日志级别
            details: 日志详情
        """
        try:
            # 确保数据库已初始化
            if hasattr(self.db_manager, '_scoped_session') and self.db_manager._scoped_session is not None:
                # 保存日志到数据库
                log_dao = self.db_manager.log_dao
                log_dao.create(
                    log_type=log_type,
                    message=message,
                    level=level,
                    details=details
                )
                # 提交事务
                self.db_manager.commit()
                
                # 清理旧日志，只保留最新的5000条
                log_dao.cleanup(5000)
        except Exception as e:
            # 如果保存到数据库失败，只记录到loguru
            loguru_logger.error(f"保存日志到数据库失败: {e}")
            # 回滚事务
            try:
                self.db_manager.rollback()
            except:
                pass


# 创建全局日志实例
logger = Logger()
