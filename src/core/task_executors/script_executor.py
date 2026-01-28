#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
脚本执行任务执行器
负责执行脚本任务
"""

from src.utils.logger import logger
from .base_executor import BaseExecutor


class ScriptExecutor(BaseExecutor):
    """
    脚本执行任务执行器
    用于执行用户定义的脚本
    """
    
    def execute(self, config):
        """
        执行脚本任务
        
        Args:
            config: 任务配置，包含以下字段：
                - script: 要执行的脚本内容
                - method_name: 可选，要执行的方法名
                
        Returns:
            dict: 任务执行结果，包含以下字段：
                - success: bool，任务是否成功执行
                - notify: bool，是否需要发送通知
                - variables: dict，返回的变量字典，包含方法返回值
        """
        script = config.get("script", "")
        method_name = config.get("method_name", "")
        
        # 初始化返回结果
        result = {
            "success": False,
            "notify": False,
            "variables": {
                "script": script[:100] + "..." if len(script) > 100 else script  # 只保存前100个字符
            }
        }
        
        if not script:
            result["notify"] = True  # 脚本为空时需要发送通知
            result["variables"]["error"] = "脚本内容为空"
            return result
        
        try:
            # 创建一个安全的执行环境
            local_vars = {}
            exec(script, {}, local_vars)
            
            # 如果指定了方法名，执行该方法并获取返回值
            if method_name:
                if method_name in local_vars and callable(local_vars[method_name]):
                    method_result = local_vars[method_name]()
                    result["variables"]["method_result"] = method_result
                    result["variables"]["result"] = f"成功执行方法 {method_name}"
                    
                    # 检查方法返回值中是否包含notify字段
                    if isinstance(method_result, dict) and "notify" in method_result:
                        result["notify"] = bool(method_result["notify"])
                    else:
                        result["notify"] = False  # 默认不发送通知
                else:
                    result["success"] = False
                    result["notify"] = True
                    result["variables"]["error"] = f"脚本中未找到可调用的方法: {method_name}"
                    return result
            else:
                result["variables"]["result"] = "脚本执行成功"
                result["notify"] = False  # 直接执行脚本时默认不发送通知
            
            result["success"] = True
        except Exception as e:
            logger.error("task_execution", f"脚本执行失败: {e}")
            result["success"] = False
            result["notify"] = True  # 执行失败时需要发送通知
            result["variables"]["error"] = str(e)
        
        return result