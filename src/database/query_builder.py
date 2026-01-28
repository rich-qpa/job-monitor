#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库查询构建器
提供统一的查询构建功能，消除DAO中的重复代码
"""

from sqlalchemy import or_
from typing import List, Optional, Tuple, Any


class SearchQueryBuilder:
    """
    搜索查询构建器
    提供统一的搜索查询构建功能
    """
    
    def __init__(self, session, model_class):
        """
        初始化查询构建器
        
        Args:
            session: 数据库会话
            model_class: 模型类
        """
        self.session = session
        self.model_class = model_class
        self.query = session.query(model_class)
        self._joins = []
        self._filters = []
    
    def add_keyword_filter(self, keyword: str, fields: List) -> 'SearchQueryBuilder':
        """
        添加关键词过滤器
        
        Args:
            keyword: 搜索关键词
            fields: 要搜索的字段列表
            
        Returns:
            SearchQueryBuilder: 自身实例，支持链式调用
        """
        if keyword and fields:
            keyword_lower = f"%{keyword.lower()}%"
            conditions = [field.ilike(keyword_lower) for field in fields]
            self._filters.append(or_(*conditions))
        return self
    
    def add_exact_filter(self, field, value: Any) -> 'SearchQueryBuilder':
        """
        添加精确匹配过滤器
        
        Args:
            field: 字段
            value: 值
            
        Returns:
            SearchQueryBuilder: 自身实例，支持链式调用
        """
        if value is not None:
            self._filters.append(field == value)
        return self
    
    def add_like_filter(self, field, value: str) -> 'SearchQueryBuilder':
        """
        添加模糊匹配过滤器
        
        Args:
            field: 字段
            value: 值
            
        Returns:
            SearchQueryBuilder: 自身实例，支持链式调用
        """
        if value:
            like_value = f"%{value}%"
            self._filters.append(field.ilike(like_value))
        return self
    
    def add_in_filter(self, field, values: List) -> 'SearchQueryBuilder':
        """
        添加IN过滤器
        
        Args:
            field: 字段
            values: 值列表
            
        Returns:
            SearchQueryBuilder: 自身实例，支持链式调用
        """
        if values:
            self._filters.append(field.in_(values))
        return self
    
    def add_date_range_filter(self, field, start_date, end_date) -> 'SearchQueryBuilder':
        """
        添加日期范围过滤器
        
        Args:
            field: 日期字段
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            SearchQueryBuilder: 自身实例，支持链式调用
        """
        if start_date:
            self._filters.append(field >= start_date)
        if end_date:
            self._filters.append(field <= end_date)
        return self
    
    def add_order_by(self, field, desc: bool = False) -> 'SearchQueryBuilder':
        """
        添加排序
        
        Args:
            field: 排序字段
            desc: 是否降序
            
        Returns:
            SearchQueryBuilder: 自身实例，支持链式调用
        """
        if desc:
            self.query = self.query.order_by(field.desc())
        else:
            self.query = self.query.order_by(field.asc())
        return self
    
    def add_pagination(self, page: int, page_size: int) -> 'SearchQueryBuilder':
        """
        添加分页
        
        Args:
            page: 页码（从1开始）
            page_size: 每页大小
            
        Returns:
            SearchQueryBuilder: 自身实例，支持链式调用
        """
        if page > 0 and page_size > 0:
            offset = (page - 1) * page_size
            self.query = self.query.offset(offset).limit(page_size)
        return self
    
    def build(self) -> Any:
        """
        构建最终查询
        
        Returns:
            Query: SQLAlchemy查询对象
        """
        # 应用所有过滤器
        if self._filters:
            self.query = self.query.filter(*self._filters)
        
        return self.query
    
    def count(self) -> int:
        """
        获取总记录数
        
        Returns:
            int: 总记录数
        """
        count_query = self.session.query(self.model_class)
        if self._filters:
            count_query = count_query.filter(*self._filters)
        return count_query.count()
    
    def execute(self) -> Tuple[List, int]:
        """
        执行查询并返回结果和总数
        
        Returns:
            Tuple[List, int]: (结果列表, 总记录数)
        """
        # 构建查询
        query = self.build()
        
        # 获取总数
        total_count = self.count()
        
        # 执行查询
        results = query.all()
        
        return results, total_count


class TaskQueryBuilder(SearchQueryBuilder):
    """
    任务查询构建器
    专门针对任务模型的查询构建
    """
    
    def __init__(self, session):
        """
        初始化任务查询构建器
        
        Args:
            session: 数据库会话
        """
        from src.database.models import Task
        super().__init__(session, Task)
    
    def add_category_filter(self, category_name: Optional[str]) -> 'TaskQueryBuilder':
        """
        添加分类过滤器
        
        Args:
            category_name: 分类名称
            
        Returns:
            TaskQueryBuilder: 自身实例，支持链式调用
        """
        if category_name:
            self._filters.append(self.model_class.category.has(name=category_name))
        return self
    
    def add_enabled_filter(self, enabled: Optional[bool]) -> 'TaskQueryBuilder':
        """
        添加启用状态过滤器
        
        Args:
            enabled: 启用状态
            
        Returns:
            TaskQueryBuilder: 自身实例，支持链式调用
        """
        if enabled is not None:
            self._filters.append(self.model_class.enabled == enabled)
        return self
    
    def add_type_filter(self, task_type: Optional[str]) -> 'TaskQueryBuilder':
        """
        添加任务类型过滤器
        
        Args:
            task_type: 任务类型
            
        Returns:
            TaskQueryBuilder: 自身实例，支持链式调用
        """
        if task_type:
            self._filters.append(self.model_class.task_type == task_type)
        return self


class NotificationQueryBuilder(SearchQueryBuilder):
    """
    通知查询构建器
    专门针对通知模型的查询构建
    """
    
    def __init__(self, session):
        """
        初始化通知查询构建器
        
        Args:
            session: 数据库会话
        """
        from src.database.models import Notification
        super().__init__(session, Notification)
    
    def add_category_filter(self, category_name: Optional[str]) -> 'NotificationQueryBuilder':
        """
        添加分类过滤器
        
        Args:
            category_name: 分类名称
            
        Returns:
            NotificationQueryBuilder: 自身实例，支持链式调用
        """
        if category_name:
            self._filters.append(self.model_class.category.has(name=category_name))
        return self
    
    def add_type_filter(self, notification_type: Optional[str]) -> 'NotificationQueryBuilder':
        """
        添加通知类型过滤器
        
        Args:
            notification_type: 通知类型
            
        Returns:
            NotificationQueryBuilder: 自身实例，支持链式调用
        """
        if notification_type:
            self._filters.append(self.model_class.type == notification_type)
        return self


class AlarmRuleQueryBuilder(SearchQueryBuilder):
    """
    报警规则查询构建器
    专门针对报警规则模型的查询构建
    """
    
    def __init__(self, session):
        """
        初始化报警规则查询构建器
        
        Args:
            session: 数据库会话
        """
        from src.database.models import AlarmRule
        super().__init__(session, AlarmRule)
    
    def add_category_filter(self, category_name: Optional[str]) -> 'AlarmRuleQueryBuilder':
        """
        添加分类过滤器
        
        Args:
            category_name: 分类名称
            
        Returns:
            AlarmRuleQueryBuilder: 自身实例，支持链式调用
        """
        if category_name:
            self._filters.append(self.model_class.category.has(name=category_name))
        return self
    
    def add_enabled_filter(self, enabled: Optional[bool]) -> 'AlarmRuleQueryBuilder':
        """
        添加启用状态过滤器
        
        Args:
            enabled: 启用状态
            
        Returns:
            AlarmRuleQueryBuilder: 自身实例，支持链式调用
        """
        if enabled is not None:
            self._filters.append(self.model_class.enabled == enabled)
        return self


class LogQueryBuilder(SearchQueryBuilder):
    """
    日志查询构建器
    专门针对日志模型的查询构建
    """
    
    def __init__(self, session):
        """
        初始化日志查询构建器
        
        Args:
            session: 数据库会话
        """
        from src.database.models import Log
        super().__init__(session, Log)
    
    def add_level_filter(self, level: Optional[str]) -> 'LogQueryBuilder':
        """
        添加日志级别过滤器
        
        Args:
            level: 日志级别
            
        Returns:
            LogQueryBuilder: 自身实例，支持链式调用
        """
        if level:
            self._filters.append(self.model_class.level == level)
        return self
    
    def add_module_filter(self, module: Optional[str]) -> 'LogQueryBuilder':
        """
        添加模块过滤器
        
        Args:
            module: 模块名称
            
        Returns:
            LogQueryBuilder: 自身实例，支持链式调用
        """
        if module:
            self._filters.append(self.model_class.module == module)
        return self