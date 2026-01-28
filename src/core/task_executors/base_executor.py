#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
任务执行器基类
定义所有任务执行器必须实现的接口
"""


class BaseExecutor:
    """
    任务执行器基类
    所有具体任务执行器都必须继承此类并实现execute方法
    """
    
    def execute(self, config):
        """
        执行任务
        
        Args:
            config: 任务配置，字典类型
            
        Returns:
            dict: 任务执行结果，包含以下字段：
                - success: bool，任务是否成功执行
                - notify: bool，是否需要发送通知
                - variables: dict，返回的变量字典
            
        Raises:
            NotImplementedError: 如果子类没有实现execute方法
        """
        raise NotImplementedError("子类必须实现execute方法")