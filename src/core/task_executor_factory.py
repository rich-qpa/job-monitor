#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
任务执行器工厂
负责创建和管理任务执行器实例
"""

from src.core.task_executors.ip_check_executor import IPCheckExecutor
from src.core.task_executors.iport_check_executor import IPortCheckExecutor
from src.core.task_executors.script_executor import ScriptExecutor
from src.utils.singleton import Singleton


class TaskExecutorFactory(Singleton):
    """
    任务执行器工厂
    负责创建和管理任务执行器实例
    使用单例模式确保全局只有一个工厂实例
    """
    
    def __init__(self):
        """
        初始化任务执行器工厂
        只在第一次创建实例时初始化
        """
        if not hasattr(self, '_executors'):
            self._initialize()
    
    def _initialize(self):
        """
        初始化任务执行器工厂
        加载所有任务执行器
        """
        # 任务类型到执行器类的映射
        self._executors = {
            "IP检测": IPCheckExecutor(),
            "IPort检测": IPortCheckExecutor(),
            "执行脚本": ScriptExecutor()
        }
    
    def get_executor(self, task_type):
        """
        获取指定类型的任务执行器
        
        Args:
            task_type: 任务类型
            
        Returns:
            BaseExecutor: 对应的任务执行器实例，如果找不到则返回None
        """
        return self._executors.get(task_type)
    
    def register_executor(self, task_type, executor):
        """
        注册新的任务执行器
        
        Args:
            task_type: 任务类型
            executor: 任务执行器实例，必须继承自BaseExecutor
        """
        from src.core.task_executors.base_executor import BaseExecutor
        
        if isinstance(executor, BaseExecutor):
            self._executors[task_type] = executor
        else:
            raise TypeError("executor必须是BaseExecutor的实例")
    
    def get_all_task_types(self):
        """
        获取所有支持的任务类型
        
        Returns:
            list: 支持的任务类型列表
        """
        return list(self._executors.keys())