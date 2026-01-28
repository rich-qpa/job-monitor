#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DAO类初始化文件
包含所有表的DAO类
"""

from sqlalchemy.orm import Session

from src.database.daos.base_dao import BaseDAO
from src.database.models import (
    Notification,
    Category,
    Task,
    AlarmRule,
    Log,
    Setting
)


class NotificationDAO(BaseDAO):
    """
    外部通知DAO
    提供对notifications表的CRUD操作
    """
    
    def __init__(self, session: Session):
        """
        初始化DAO
        
        Args:
            session: SQLAlchemy会话对象
        """
        super().__init__(session, Notification)
    
    def search(self, keyword=None, name_keyword=None, desc_keyword=None, category_name=None, page=None, page_size=None):
        """
        根据条件搜索通知，支持分页
        
        Args:
            keyword: 搜索关键词，用于模糊匹配名称或描述，可选
            name_keyword: 名称搜索关键词，用于模糊匹配名称，可选
            desc_keyword: 描述搜索关键词，用于模糊匹配描述，可选
            category_name: 分类名称，可选
            page: 页码，从1开始，可选
            page_size: 每页记录数，可选
            
        Returns:
            tuple: (通知列表, 总记录数)
                - 通知列表: 符合条件的通知对象列表
                - 总记录数: 符合条件的通知总条数
        """
        # 构建基础查询
        query = self.session.query(Notification)
        
        # 应用过滤条件
        if keyword:
            keyword_lower = f"%{keyword.lower()}%"
            query = query.filter(
                (Notification.name.ilike(keyword_lower)) |
                (Notification.description.ilike(keyword_lower))
            )
        
        if name_keyword:
            name_keyword_lower = f"%{name_keyword.lower()}%"
            query = query.filter(Notification.name.ilike(name_keyword_lower))
        
        if desc_keyword:
            desc_keyword_lower = f"%{desc_keyword.lower()}%"
            query = query.filter(Notification.description.ilike(desc_keyword_lower))
        
        if category_name:
            query = query.filter(Notification.category_name == category_name)
        
        # 获取总记录数
        total_count = query.count()
        
        # 应用排序
        query = query.order_by(Notification.created_at.desc())
        
        # 应用分页
        if page and page_size:
            offset = (page - 1) * page_size
            query = query.offset(offset).limit(page_size)
        
        # 执行查询
        notifications = query.all()
        
        return notifications, total_count


class CategoryDAO(BaseDAO):
    """
    分类DAO
    提供对categories表的CRUD操作
    """
    
    def __init__(self, session: Session):
        """
        初始化DAO
        
        Args:
            session: SQLAlchemy会话对象
        """
        super().__init__(session, Category)


class TaskDAO(BaseDAO):
    """
    定时任务DAO
    提供对tasks表的CRUD操作
    """
    
    def __init__(self, session: Session):
        """
        初始化DAO
        
        Args:
            session: SQLAlchemy会话对象
        """
        super().__init__(session, Task)
    
    def get_enabled_tasks(self):
        """
        获取所有启用的任务
        
        Returns:
            list: 启用的任务对象列表
        """
        return self.session.query(Task).filter(Task.enabled == True).all()
    
    def search(self, keyword=None, name_keyword=None, desc_keyword=None, category_name=None, page=None, page_size=None):
        """
        根据条件搜索任务，支持分页
        
        Args:
            keyword: 搜索关键词，用于模糊匹配名称或描述，可选
            name_keyword: 名称搜索关键词，用于模糊匹配名称，可选
            desc_keyword: 描述搜索关键词，用于模糊匹配描述，可选
            category_name: 分类名称，可选
            page: 页码，从1开始，可选
            page_size: 每页记录数，可选
            
        Returns:
            tuple: (任务列表, 总记录数)
                - 任务列表: 符合条件的任务对象列表
                - 总记录数: 符合条件的任务总条数
        """
        # 构建基础查询
        query = self.session.query(Task)
        
        # 应用过滤条件
        if keyword:
            keyword_lower = f"%{keyword.lower()}%"
            query = query.filter(
                (Task.name.ilike(keyword_lower)) |
                (Task.description.ilike(keyword_lower))
            )
        
        if name_keyword:
            name_keyword_lower = f"%{name_keyword.lower()}%"
            query = query.filter(Task.name.ilike(name_keyword_lower))
        
        if desc_keyword:
            desc_keyword_lower = f"%{desc_keyword.lower()}%"
            query = query.filter(Task.description.ilike(desc_keyword_lower))
        
        if category_name:
            query = query.filter(Task.category_name == category_name)
        
        # 获取总记录数
        total_count = query.count()
        
        # 应用排序
        query = query.order_by(Task.created_at.desc())
        
        # 应用分页
        if page and page_size:
            offset = (page - 1) * page_size
            query = query.offset(offset).limit(page_size)
        
        # 执行查询
        tasks = query.all()
        
        return tasks, total_count


class AlarmRuleDAO(BaseDAO):
    """
    报警规则DAO
    提供对alarm_rules表的CRUD操作
    """
    
    def __init__(self, session: Session):
        """
        初始化DAO
        
        Args:
            session: SQLAlchemy会话对象
        """
        super().__init__(session, AlarmRule)
    
    def get_by_task_id(self, task_id):
        """
        根据任务ID获取关联的报警规则
        
        Args:
            task_id: 任务ID
            
        Returns:
            list: 报警规则对象列表
        """
        return self.session.query(AlarmRule).filter(AlarmRule.task_id == task_id).all()
    
    def get_by_notification_id(self, notification_id):
        """
        根据通知ID获取关联的报警规则
        
        Args:
            notification_id: 通知ID
            
        Returns:
            list: 报警规则对象列表
        """
        from src.database.models import AlarmRuleNotification
        return self.session.query(AlarmRule).join(AlarmRuleNotification).filter(
            AlarmRuleNotification.notification_id == notification_id
        ).all()
    
    def get_by_status(self, status):
        """
        根据报警状态获取报警规则
        
        Args:
            status: 报警状态
            
        Returns:
            list: 报警规则对象列表
        """
        return self.session.query(AlarmRule).filter(AlarmRule.alarm_status == status).all()
    
    def search(self, keyword=None, name_keyword=None, desc_keyword=None, category_name=None, page=None, page_size=None):
        """
        根据条件搜索报警规则，支持分页
        
        Args:
            keyword: 搜索关键词，用于模糊匹配名称或描述，可选
            name_keyword: 名称搜索关键词，用于模糊匹配名称，可选
            desc_keyword: 描述搜索关键词，用于模糊匹配描述，可选
            category_name: 分类名称，可选
            page: 页码，从1开始，可选
            page_size: 每页记录数，可选
            
        Returns:
            tuple: (报警规则列表, 总记录数)
                - 报警规则列表: 符合条件的报警规则对象列表
                - 总记录数: 符合条件的报警规则总条数
        """
        # 构建基础查询
        query = self.session.query(AlarmRule)
        
        # 应用过滤条件
        if keyword:
            keyword_lower = f"%{keyword.lower()}%"
            query = query.filter(
                (AlarmRule.name.ilike(keyword_lower)) |
                (AlarmRule.description.ilike(keyword_lower))
            )
        
        if name_keyword:
            name_keyword_lower = f"%{name_keyword.lower()}%"
            query = query.filter(AlarmRule.name.ilike(name_keyword_lower))
        
        if desc_keyword:
            desc_keyword_lower = f"%{desc_keyword.lower()}%"
            query = query.filter(AlarmRule.description.ilike(desc_keyword_lower))
        
        if category_name:
            query = query.filter(AlarmRule.category_name == category_name)
        
        # 获取总记录数
        total_count = query.count()
        
        # 应用排序
        query = query.order_by(AlarmRule.created_at.desc())
        
        # 应用分页
        if page and page_size:
            offset = (page - 1) * page_size
            query = query.offset(offset).limit(page_size)
        
        # 执行查询
        alarm_rules = query.all()
        
        return alarm_rules, total_count
    
    def update_alarm_status(self, id, status):
        """
        更新报警规则的报警状态
        
        Args:
            id: 报警规则ID
            status: 新的报警状态
            
        Returns:
            AlarmRule or None: 更新后的报警规则对象或None
        """
        return self.update(id, alarm_status=status)
    
    def get_notifications(self, alarm_rule_id):
        """
        获取报警规则关联的所有通知
        
        Args:
            alarm_rule_id: 报警规则ID
            
        Returns:
            list: 通知对象列表
        """
        from src.database.models import AlarmRuleNotification
        return self.session.query(Notification).join(AlarmRuleNotification).filter(
            AlarmRuleNotification.alarm_rule_id == alarm_rule_id
        ).all()
    
    def add_notification(self, alarm_rule_id, notification_id):
        """
        为报警规则添加关联通知
        
        Args:
            alarm_rule_id: 报警规则ID
            notification_id: 通知ID
        """
        from src.database.models import AlarmRuleNotification
        association = AlarmRuleNotification(
            alarm_rule_id=alarm_rule_id,
            notification_id=notification_id
        )
        self.session.add(association)
        self.session.commit()
    
    def remove_notification(self, alarm_rule_id, notification_id):
        """
        移除报警规则的关联通知
        
        Args:
            alarm_rule_id: 报警规则ID
            notification_id: 通知ID
        """
        from src.database.models import AlarmRuleNotification
        self.session.query(AlarmRuleNotification).filter(
            AlarmRuleNotification.alarm_rule_id == alarm_rule_id,
            AlarmRuleNotification.notification_id == notification_id
        ).delete()
        self.session.commit()
    
    def set_notifications(self, alarm_rule_id, notification_ids):
        """
        设置报警规则的关联通知列表（替换现有关联）
        
        Args:
            alarm_rule_id: 报警规则ID
            notification_ids: 通知ID列表
        """
        from src.database.models import AlarmRuleNotification
        
        # 先移除所有现有关联
        self.session.query(AlarmRuleNotification).filter(
            AlarmRuleNotification.alarm_rule_id == alarm_rule_id
        ).delete()
        
        # 添加新关联
        for notification_id in notification_ids:
            association = AlarmRuleNotification(
                alarm_rule_id=alarm_rule_id,
                notification_id=notification_id
            )
            self.session.add(association)
        
        self.session.commit()
    
    def get_notification_ids(self, alarm_rule_id):
        """
        获取报警规则关联的所有通知ID
        
        Args:
            alarm_rule_id: 报警规则ID
            
        Returns:
            list: 通知ID列表
        """
        from src.database.models import AlarmRuleNotification
        return [assoc.notification_id for assoc in self.session.query(AlarmRuleNotification).filter(
            AlarmRuleNotification.alarm_rule_id == alarm_rule_id
        ).all()]


class LogDAO(BaseDAO):
    """
    日志DAO
    提供对logs表的CRUD操作
    同时用于存储和查询任务执行记录
    """
    
    def __init__(self, session: Session):
        """
        初始化DAO
        
        Args:
            session: SQLAlchemy会话对象
        """
        super().__init__(session, Log)
    
    def cleanup(self, max_records=5000):
        """
        清理旧日志，只保留最新的指定数量的日志
        
        Args:
            max_records: 最大保留日志条数，默认为5000
        """
        # 获取当前日志总数
        total_count = self.session.query(Log).count()
        
        if total_count > max_records:
            # 计算需要删除的日志数量
            delete_count = total_count - max_records
            
            # 获取需要删除的日志ID列表（最旧的delete_count条）
            old_logs = self.session.query(Log).order_by(Log.created_at.asc()).limit(delete_count).all()
            old_log_ids = [log.id for log in old_logs]
            
            # 删除旧日志
            if old_log_ids:
                self.session.query(Log).filter(Log.id.in_(old_log_ids)).delete(synchronize_session=False)
                self.session.commit()
    
    def get_by_level(self, level):
        """
        根据日志级别获取日志
        
        Args:
            level: 日志级别
            
        Returns:
            list: 日志对象列表
        """
        return self.session.query(Log).filter(Log.level == level).all()
    
    def get_by_type(self, log_type):
        """
        根据日志类型获取日志
        
        Args:
            log_type: 日志类型
            
        Returns:
            list: 日志对象列表
        """
        return self.session.query(Log).filter(Log.log_type == log_type).all()
    
    def search(self, log_type=None, level=None, keyword=None, page=None, page_size=None):
        """
        根据条件搜索日志，支持分页
        
        Args:
            log_type: 日志类型，可选
            level: 日志级别，可选
            keyword: 搜索关键词，用于模糊匹配消息内容，可选
            page: 页码，从1开始，可选
            page_size: 每页记录数，可选
            
        Returns:
            tuple: (日志列表, 总记录数)
                - 日志列表: 符合条件的日志对象列表
                - 总记录数: 符合条件的日志总条数
        """
        # 1. 构建基础查询
        query = self._build_search_query(log_type, level, keyword)
        
        # 2. 获取总记录数
        total_count = query.count()
        
        # 3. 应用排序
        query = self._apply_sorting(query)
        
        # 4. 应用分页
        query = self._apply_pagination(query, page, page_size)
        
        # 5. 执行查询
        logs = query.all()
        
        return logs, total_count
    
    def _build_search_query(self, log_type=None, level=None, keyword=None):
        """
        构建搜索查询
        
        Args:
            log_type: 日志类型，可选
            level: 日志级别，可选
            keyword: 搜索关键词，可选
            
        Returns:
            sqlalchemy.orm.query.Query: 构建好的查询对象
        """
        from sqlalchemy import or_
        
        # 构建基础查询
        query = self.session.query(Log)
        
        # 添加类型条件
        query = self._add_log_type_condition(query, log_type)
        
        # 添加级别条件
        query = self._add_level_condition(query, level)
        
        # 添加关键词条件
        query = self._add_keyword_condition(query, keyword)
        
        return query
    
    def _add_log_type_condition(self, query, log_type):
        """
        添加日志类型条件
        
        Args:
            query: 原始查询对象
            log_type: 日志类型，可选
            
        Returns:
            sqlalchemy.orm.query.Query: 添加条件后的查询对象
        """
        from sqlalchemy import or_
        
        if log_type:
            # 系统日志包括多种类型
            if log_type == "system":
                # 系统日志包括 application、scheduler 和 logs 类型
                query = query.filter(or_(
                    Log.log_type == "application",
                    Log.log_type == "scheduler",
                    Log.log_type == "logs"
                ))
            else:
                query = query.filter(Log.log_type == log_type)
        
        return query
    
    def _add_level_condition(self, query, level):
        """
        添加日志级别条件
        
        Args:
            query: 原始查询对象
            level: 日志级别，可选
            
        Returns:
            sqlalchemy.orm.query.Query: 添加条件后的查询对象
        """
        if level:
            query = query.filter(Log.level == level)
        
        return query
    
    def _add_keyword_condition(self, query, keyword):
        """
        添加关键词条件（模糊搜索）
        
        Args:
            query: 原始查询对象
            keyword: 搜索关键词，可选
            
        Returns:
            sqlalchemy.orm.query.Query: 添加条件后的查询对象
        """
        from sqlalchemy import or_
        
        if keyword:
            keyword = f"%{keyword}%"
            query = query.filter(or_(
                Log.message.like(keyword),
                Log.details.like(keyword)
            ))
        
        return query
    
    def _apply_sorting(self, query):
        """
        应用排序
        
        Args:
            query: 原始查询对象
            
        Returns:
            sqlalchemy.orm.query.Query: 排序后的查询对象
        """
        # 按创建时间倒序排序
        return query.order_by(Log.created_at.desc())
    
    def _apply_pagination(self, query, page, page_size):
        """
        应用分页
        
        Args:
            query: 原始查询对象
            page: 页码，从1开始，可选
            page_size: 每页记录数，可选
            
        Returns:
            sqlalchemy.orm.query.Query: 分页后的查询对象
        """
        if page and page_size:
            offset = (page - 1) * page_size
            query = query.offset(offset).limit(page_size)
        
        return query
    
    def get_by_task_id(self, task_id):
        """
        根据任务ID获取执行记录
        
        Args:
            task_id: 任务ID
            
        Returns:
            list: 任务执行记录日志列表
        """
        # 使用log_type和message字段过滤任务执行记录
        # log_type为"task_execution"，message包含任务ID
        return self.session.query(Log).filter(
            Log.log_type == "task_execution",
            Log.message.contains(str(task_id))
        ).order_by(Log.created_at.desc()).all()


class SettingDAO(BaseDAO):
    """
    设置DAO
    提供对settings表的CRUD操作
    """
    
    def __init__(self, session: Session):
        """
        初始化DAO
        
        Args:
            session: SQLAlchemy会话对象
        """
        super().__init__(session, Setting)
    
    def get_by_key(self, key):
        """
        根据键名获取设置值
        
        Args:
            key: 设置键名
            
        Returns:
            Setting or None: 设置对象或None
        """
        return self.session.query(Setting).filter(Setting.key == key).first()
    
    def set_setting(self, key, value, description=""):
        """
        设置或更新设置值
        
        Args:
            key: 设置键名
            value: 设置值
            description: 设置描述
            
        Returns:
            Setting: 设置对象
        """
        setting = self.get_by_key(key)
        if setting:
            return self.update(setting.id, value=value, description=description)
        else:
            return self.create(key=key, value=value, description=description)
    
    def get_value(self, key, default=None):
        """
        获取设置值，不存在时返回默认值
        
        Args:
            key: 设置键名
            default: 默认值
            
        Returns:
            str or None: 设置值或默认值
        """
        setting = self.get_by_key(key)
        return setting.value if setting else default
    
    def delete_setting(self, key):
        """
        删除设置
        
        Args:
            key: 设置键名
            
        Returns:
            bool: 删除是否成功
        """
        setting = self.get_by_key(key)
        if setting:
            return self.delete(setting.id)
        return False
