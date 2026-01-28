#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模板渲染工具类
负责使用Jinja2模板引擎替换文本中的变量
"""

import os
from datetime import datetime
from jinja2 import Template, StrictUndefined
from src.utils.logger import logger


class TemplateRenderer:
    """
    模板渲染工具类
    负责使用Jinja2模板引擎替换文本中的变量
    """
    
    def render(self, content, task, result):
        """
        使用Jinja2模板引擎替换文本中的变量
        
        Args:
            content: 包含变量占位符的文本
            task: 任务对象，包含任务的相关信息
            result: 任务执行结果，包含是否成功、是否需要通知等信息
            
        Returns:
            str: 替换变量后的文本
        """
        # 构建变量字典
        variables = {
            "task_name": task.name,
            "task_type": task.task_type,
            "execution_time": datetime.now().isoformat(),
            "status": "success" if result.get("success", False) else "failed",
            "error": result.get("error", ""),
            "duration": f"{result.get('duration', 0):.2f}"
        }
        
        # 合并环境变量（优先级较低，可被其他变量覆盖）
        variables.update(os.environ)
        
        # 合并自定义变量（优先级高于环境变量）
        variables.update(result.get("variables", {}))
        
        # 使用Jinja2模板引擎执行变量替换
        template = Template(content, undefined=StrictUndefined)
        try:
            return template.render(**variables)
        except Exception as e:
            # 如果模板渲染失败，返回原始内容
            logger.error("notification", f"模板渲染失败: {e}，使用原始内容")
            return content
    
    def render_string(self, content, variables):
        """
        渲染字符串模板，使用提供的变量字典
        
        Args:
            content: 包含变量占位符的文本
            variables: 变量字典
            
        Returns:
            str: 替换变量后的文本
        """
        # 创建变量副本，避免修改原始字典
        render_vars = dict(variables)
        
        # 合并环境变量（优先级较低，可被其他变量覆盖）
        render_vars.update(os.environ)
        
        template = Template(content, undefined=StrictUndefined)
        try:
            return template.render(**render_vars)
        except Exception as e:
            # 如果模板渲染失败，返回原始内容
            logger.error("notification", f"字符串模板渲染失败: {e}，使用原始内容")
            return content
