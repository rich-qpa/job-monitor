#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库管理器
负责初始化数据库和提供数据库操作接口
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session

from src.database.daos import (
    NotificationDAO,
    CategoryDAO,
    TaskDAO,
    AlarmRuleDAO,
    LogDAO,
    SettingDAO
)
from src.database.models import Base
from src.utils.singleton import Singleton


class DatabaseManager(Singleton):
    """
    数据库管理器类
    使用线程安全的单例模式实现
    """
    
    def __new__(cls):
        """
        创建单例实例
        
        Returns:
            DatabaseManager: 数据库管理器实例
        """
        instance = super(DatabaseManager, cls).__new__(cls)
        # 只在第一次创建实例时初始化属性
        if not hasattr(instance, '_engine'):
            instance._engine = None
            instance._Session = None
            instance._scoped_session = None
            # DAO类映射字典
        instance._dao_classes = {
            'notification': NotificationDAO,
            'category': CategoryDAO,
            'task': TaskDAO,
            'alarm_rule': AlarmRuleDAO,
            'log': LogDAO,
            'setting': SettingDAO
        }
        return instance
    
    def init(self, db_path):
        """
        初始化数据库连接
        
        Args:
            db_path: 数据库文件路径
        """
        if self._engine is None:
            # 记录数据库初始化日志（直接使用print，避免递归调用）
            print(f"[{self.__class__.__name__}] 初始化数据库连接，数据库路径: {db_path}")
            
            # 创建数据库引擎，添加 check_same_thread=False 解决线程安全问题
            self._engine = create_engine(f'sqlite:///{db_path}?check_same_thread=False', echo=False)
            

            # 创建表
            Base.metadata.create_all(self._engine)
            
            # 创建会话工厂
            self._Session = sessionmaker(bind=self._engine)
            
            # 创建线程安全的会话
            self._scoped_session = scoped_session(self._Session)
    
    def get_session(self):
        """
        获取当前线程的会话
        
        Returns:
            Session: 当前线程的会话对象
        """
        return self._scoped_session()
    
    def get_dao(self, name):
        """
        获取DAO实例
        
        Args:
            name: DAO名称
            
        Returns:
            BaseDAO: DAO实例
        """
        # 为当前线程创建DAO实例
        session = self.get_session()
        
        dao_class = self._dao_classes.get(name)
        if dao_class:
            return dao_class(session)
        else:
            raise ValueError(f"Unknown DAO: {name}")
    
    def register_dao(self, name, dao_class):
        """
        注册新的DAO类型
        
        Args:
            name: DAO名称
            dao_class: DAO类，必须继承自BaseDAO
        """
        from src.database.daos.base_dao import BaseDAO
        
        if issubclass(dao_class, BaseDAO):
            self._dao_classes[name] = dao_class
        else:
            raise TypeError(f"{dao_class} must be a subclass of BaseDAO")
    
    def commit(self):
        """
        提交当前线程的会话更改
        """
        session = self.get_session()
        session.commit()
    
    def rollback(self):
        """
        回滚当前线程的会话更改
        """
        session = self.get_session()
        session.rollback()
    
    @property
    def notification_dao(self):
        """
        获取外部通知DAO
        
        Returns:
            NotificationDAO: 外部通知DAO实例
        """
        return self.get_dao('notification')
    
    @property
    def task_dao(self):
        """
        获取定时任务DAO
        
        Returns:
            TaskDAO: 定时任务DAO实例
        """
        return self.get_dao('task')
    
    @property
    def alarm_rule_dao(self):
        """
        获取报警规则DAO
        
        Returns:
            AlarmRuleDAO: 报警规则DAO实例
        """
        return self.get_dao('alarm_rule')
    
    @property
    def log_dao(self):
        """
        获取日志DAO
        同时用于存储和查询任务执行记录
        
        Returns:
            LogDAO: 日志DAO实例
        """
        return self.get_dao('log')
    
    @property
    def setting_dao(self):
        """
        获取设置DAO
        用于存储和查询系统设置
        
        Returns:
            SettingDAO: 设置DAO实例
        """
        return self.get_dao('setting')
    
    @property
    def category_dao(self):
        """
        获取分类DAO
        用于存储和查询分类
        
        Returns:
            CategoryDAO: 分类DAO实例
        """
        return self.get_dao('category')
    
    def close(self):
        """
        关闭数据库连接
        """
        if self._scoped_session:
            self._scoped_session.remove()
            self._scoped_session = None
        if self._engine:
            self._engine.dispose()
            self._engine = None
    
    # get_instance方法已由Singleton基类提供，无需重复实现

