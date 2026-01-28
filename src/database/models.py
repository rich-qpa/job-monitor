#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SQLAlchemy模型定义
对应数据库中的所有表
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, DateTime, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

# 创建Base类
Base = declarative_base()


class Category(Base):
    """
    分类模型
    对应categories表
    """
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    type = Column(String, nullable=False)  # 分类类型
    name = Column(String, nullable=False)  # 分类名称
    icon = Column(String, nullable=False, default='APPLICATION')  # 分类图标
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # 确保相同type的分类name不能重复
    __table_args__ = (
        UniqueConstraint('type', 'name', name='uq_category_type_name'),
    )


class Notification(Base):
    """
    外部通知模型
    对应notifications表
    使用JSON存储通知配置，支持多种通知类型
    """
    __tablename__ = 'notifications'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True, default='')  # 通知描述
    category_name = Column(String, nullable=True)  # 关联分类名称
    notification_type = Column(String, nullable=False, default='http')  # http或email
    configuration = Column(Text, nullable=False, default='{}')  # JSON格式的通知配置
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Task(Base):
    """
    定时任务模型
    对应tasks表
    """
    __tablename__ = 'tasks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True, default='')  # 任务描述
    category_name = Column(String, nullable=True)  # 关联分类名称
    cron_expression = Column(String, nullable=False)
    task_type = Column(String, nullable=False)
    config = Column(Text, nullable=False)
    retry_count = Column(Integer, default=0)
    enabled = Column(Boolean, default=True)
    start_time = Column(DateTime(timezone=True))
    end_time = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# 报警规则和通知的多对多关联表
class AlarmRuleNotification(Base):
    """
    报警规则和通知的多对多关联表
    """
    __tablename__ = 'alarm_rule_notifications'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    alarm_rule_id = Column(Integer, ForeignKey('alarm_rules.id', ondelete='CASCADE'))
    notification_id = Column(Integer, ForeignKey('notifications.id', ondelete='CASCADE'))


class AlarmRule(Base):
    """
    报警规则模型
    对应alarm_rules表
    """
    __tablename__ = 'alarm_rules'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True, default='')  # 规则描述
    category_name = Column(String, nullable=True)  # 关联分类名称
    task_id = Column(Integer, ForeignKey('tasks.id', ondelete='CASCADE'))
    suppression_type = Column(String, nullable=False, default='repeat')  # 'repeat'重复报警或'auto'自动抑制
    suppressed = Column(Boolean, default=False)  # 是否处于抑制状态
    alarm_status = Column(String, nullable=False, default='normal')  # 'normal', 'alarm', 'recovered'
    last_alert_at = Column(DateTime(timezone=True))  # 上次告警时间
    variables = Column(Text, nullable=False, default='{}')  # JSON格式的规则变量
    condition_groups = Column(Text, nullable=False, default='[]')  # JSON格式的条件组配置
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Log(Base):
    """
    日志模型
    对应logs表
    同时用于存储任务执行记录
    """
    __tablename__ = 'logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    log_type = Column(String, nullable=False)
    message = Column(String, nullable=False)
    level = Column(String, nullable=False)
    details = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Setting(Base):
    """
    设置模型
    对应settings表
    存储系统级别的配置选项
    """
    __tablename__ = 'settings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String, nullable=False, unique=True)
    value = Column(Text, nullable=False, default='')
    description = Column(String, nullable=True, default='')
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
