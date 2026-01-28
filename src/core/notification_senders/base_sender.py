#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通知发送器基类
定义所有通知发送器必须实现的接口
"""

from src.utils.template_renderer import TemplateRenderer


class BaseNotificationSender:
    """
    通知发送器基类
    所有具体通知发送器都必须继承此类并实现send方法
    """
    
    def __init__(self):
        """
        初始化通知发送器
        """
        self.template_renderer = TemplateRenderer()
    
    def send(self, notification, task, result):
        """
        发送通知
        
        Args:
            notification: 通知对象，包含通知的配置信息
            task: 任务对象，包含任务的相关信息
            result: 任务执行结果，包含是否成功、是否需要通知等信息
            
        Returns:
            bool: 通知发送是否成功
            
        Raises:
            NotImplementedError: 如果子类没有实现send方法
        """
        raise NotImplementedError("子类必须实现send方法")
    
    def _replace_variables(self, content, task, result):
        """
        使用模板渲染工具替换文本中的变量
        
        Args:
            content: 包含变量占位符的文本
            task: 任务对象，包含任务的相关信息
            result: 任务执行结果，包含是否成功、是否需要通知等信息
            
        Returns:
            str: 替换变量后的文本
        """
        return self.template_renderer.render(content, task, result)