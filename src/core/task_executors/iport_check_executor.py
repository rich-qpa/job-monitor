#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IP端口检测任务执行器
负责执行IP端口检测任务
"""

import socket

from src.utils.logger import logger
from .base_executor import BaseExecutor


class IPortCheckExecutor(BaseExecutor):
    """
    IP端口检测任务执行器
    用于检测指定IP和端口是否可达
    """
    
    def execute(self, config):
        """
        执行IP端口检测任务
        
        Args:
            config: 任务配置，包含以下字段：
                - ip: 要检测的IP地址
                - port: 要检测的端口号
                - max_delay: 最大延迟时间（毫秒），默认1000ms
                
        Returns:
            dict: 任务执行结果，包含以下字段：
                - success: bool，任务是否成功执行
                - notify: bool，是否需要发送通知
                - variables: dict，返回的变量字典
        """
        ip = config.get("ip")
        port = config.get("port")
        max_delay = config.get("max_delay", 1000)
        
        # 初始化返回结果
        result = {
            "success": False,
            "notify": False,
            "variables": {
                "ip": ip,
                "port": port,
                "max_delay": max_delay
            }
        }
        
        try:
            # 创建socket连接
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(max_delay / 1000)  # 转换为秒
            
            # 尝试连接IP和端口
            sock.connect((ip, port))
            sock.close()
            
            result["success"] = True
            result["notify"] = False  # 成功时不需要发送通知
        except socket.timeout:
            # 超时异常，需要发送通知
            logger.error("task_execution", f"IP端口检测超时: IP={ip}, Port={port}, MaxDelay={max_delay}ms")
            result["success"] = False
            result["notify"] = True  # 超时失败时需要发送通知
            result["variables"]["error"] = "检测超时"
        except Exception as e:
            # 其他异常，也需要发送通知
            logger.error("task_execution", f"IP端口检测失败: {e}")
            result["success"] = False
            result["notify"] = True  # 其他失败时需要发送通知
            result["variables"]["error"] = str(e)
        
        return result