#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础DAO类
提供通用的CRUD操作方法
"""

from sqlalchemy.orm import Session


class BaseDAO:
    """
    基础DAO类
    提供通用的CRUD操作方法
    """
    
    def __init__(self, session: Session, model_class):
        """
        初始化DAO
        
        Args:
            session: SQLAlchemy会话对象
            model_class: 对应的模型类
        """
        self.session = session
        self.model_class = model_class
    
    def create(self, **kwargs):
        """
        创建新记录
        
        Args:
            **kwargs: 记录的属性值
            
        Returns:
            model_class: 创建的记录对象
        """
        instance = self.model_class(**kwargs)
        self.session.add(instance)
        self.session.commit()
        self.session.refresh(instance)
        return instance
    
    def get_by_id(self, id):
        """
        根据ID获取记录
        
        Args:
            id: 记录ID
            
        Returns:
            model_class or None: 记录对象或None
        """
        # 清除会话缓存，确保获取最新数据
        self.session.expire_all()
        return self.session.query(self.model_class).filter(self.model_class.id == id).first()
    
    def get_all(self):
        """
        获取所有记录
        
        Returns:
            list: 记录对象列表
        """
        # 清除会话缓存，确保获取最新数据
        self.session.expire_all()
        return self.session.query(self.model_class).all()
    
    def update(self, id, **kwargs):
        """
        更新记录
        
        Args:
            id: 记录ID
            **kwargs: 要更新的属性值
            
        Returns:
            model_class or None: 更新后的记录对象或None
        """
        instance = self.session.query(self.model_class).filter(self.model_class.id == id).first()
        if instance:
            for key, value in kwargs.items():
                setattr(instance, key, value)
            self.session.commit()
            self.session.refresh(instance)
        return instance
    
    def delete(self, id):
        """
        删除记录
        
        Args:
            id: 记录ID
            
        Returns:
            bool: 删除是否成功
        """
        instance = self.get_by_id(id)
        if instance:
            self.session.delete(instance)
            self.session.commit()
            return True
        return False
    
    def filter_by(self, **kwargs):
        """
        根据条件过滤记录
        
        Args:
            **kwargs: 过滤条件
            
        Returns:
            list: 符合条件的记录对象列表
        """
        return self.session.query(self.model_class).filter_by(**kwargs).all()
    
    def delete_all(self):
        """
        删除所有记录
        
        Returns:
            int: 删除的记录数量
        """
        result = self.session.query(self.model_class).delete()
        self.session.commit()
        return result
