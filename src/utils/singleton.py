#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单例模式基类
提供统一的线程安全单例实现
"""

import threading


class Singleton:
    """
    单例模式基类
    使用线程安全的方式实现单例模式
    子类只需继承此类，无需自己实现单例逻辑
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, *args, **kwargs):
        """
        创建单例实例
        
        Returns:
            Singleton: 单例实例
        """
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(Singleton, cls).__new__(cls)
        return cls._instance
    
    @classmethod
    def get_instance(cls):
        """
        获取单例实例
        
        Returns:
            Singleton: 单例实例
        """
        return cls()
