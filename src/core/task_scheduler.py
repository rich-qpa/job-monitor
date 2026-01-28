#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
任务调度器模块
负责定时执行任务
"""

from contextlib import suppress
import json
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from src.core.task_executor_factory import TaskExecutorFactory
from src.core.alarm_rule_manager import AlarmRuleManager
from src.core.notification_handler import NotificationHandler
from src.database.db_manager import DatabaseManager
from src.utils.logger import logger
from src.utils.singleton import Singleton


class TaskScheduler(Singleton):
    """
    任务调度器类
    负责定时执行任务
    """
    
    def __init__(self):
        """
        初始化任务调度器
        """
        if hasattr(self, '_initialized') and self._initialized:
            return
        
        self.scheduler = BackgroundScheduler()
        self.db_manager = DatabaseManager.get_instance()
        self.executor_factory = TaskExecutorFactory()
        # 初始化通知发送器工厂
        from src.core.notification_sender_factory import NotificationSenderFactory
        self.notification_sender_factory = NotificationSenderFactory()
        # 初始化报警规则管理器
        self.alarm_rule_manager = AlarmRuleManager(self.db_manager)
        # 初始化通知处理器
        self.notification_handler = NotificationHandler(self.db_manager, self.notification_sender_factory)
        self._initialized = False
    
    def start(self):
        """
        启动任务调度器
        """
        if not self._initialized:
            # 加载所有启用的任务
            self._load_tasks()
            # 启动调度器
            self.scheduler.start()
            self._initialized = True
            logger.info_db("scheduler", "任务调度器启动成功")
    
    def stop(self):
        """
        停止任务调度器
        """
        if self._initialized:
            self.scheduler.shutdown()
            self._initialized = False
            logger.info_db("scheduler", "任务调度器停止成功")
    
    def _load_tasks(self):
        """
        从数据库加载所有启用的任务
        """
        try:
            # 获取所有启用的任务
            tasks = self.db_manager.task_dao.get_enabled_tasks()
            
            for task in tasks:
                # 添加任务到调度器
                self._add_task_to_scheduler(task)
                
            logger.info_db("scheduler", f"加载了 {len(tasks)} 个启用的任务")
        except Exception as e:
            logger.error_db("scheduler", f"加载任务失败: {e}")
    
    def _add_task_to_scheduler(self, task):
        """
        将任务添加到调度器
        
        Args:
            task: 任务对象
        """
        try:
            # 先检查cron表达式格式，避免CronTrigger.from_crontab抛出异常
            cron_fields = task.cron_expression.split()
            if len(cron_fields) != 5:
                logger.error_db("scheduler", f"任务 {task.name} 的cron表达式格式错误，应为5个字段，实际为{len(cron_fields)}个字段")
                return
            
            # 创建任务执行函数，使用任务ID而不是直接传递任务对象
            def task_func():
                # 在当前线程中重新获取任务对象
                current_task = self.db_manager.task_dao.get_by_id(task.id)
                if current_task:
                    self._execute_task(current_task)
                else:
                    logger.error_db("scheduler", f"执行任务时找不到任务，任务ID: {task.id}")
            
            # 尝试解析cron表达式
            trigger = CronTrigger.from_crontab(task.cron_expression)
            
            # 添加任务到调度器
            self.scheduler.add_job(
                func=task_func,
                trigger=trigger,
                id=str(task.id),
                name=task.name,
                replace_existing=True
            )
            
            logger.info_db("scheduler", f"任务 {task.name} 添加到调度器")
        except ValueError as e:
            logger.error_db("scheduler", f"任务 {task.name} 的cron表达式格式错误: {e}")
        except Exception as e:
            logger.error_db("scheduler", f"添加任务 {task.name} 到调度器失败: {e}")
    
    def _execute_task(self, task):
        """
        执行任务的主方法
        
        Args:
            task: 任务对象
        """
        try:
            # 1. 检查任务执行时间范围
            if not self._check_execution_time(task):
                return
            
            # 2. 记录任务开始执行
            start_time = self._record_task_start(task)
            
            # 3. 解析任务配置
            config = self._parse_task_config(task)
            
            # 4. 执行任务逻辑
            execution_result = self._execute_task_logic(task, config)
            
            # 5. 记录任务执行结果
            self._record_task_result(task, start_time, execution_result)
            
            # 6. 处理任务通知
            self.notification_handler.handle_task_notification(task, execution_result)
            
            # 7. 更新报警规则状态
            self.alarm_rule_manager.update_alarm_rules(task, execution_result)
            
            # 8. 提交会话
            self.db_manager.commit()
            
        except Exception as e:
            # 9. 处理执行异常
            self._handle_execution_exception(task, e, start_time)
    
    def _check_execution_time(self, task):
        """
        检查任务是否在执行时间范围内
        
        Args:
            task: 任务对象
            
        Returns:
            bool: 如果在时间范围内返回True，否则返回False
        """
        now = datetime.now()
        should_execute = True
        
        # 如果有开始时间，检查当前时间是否大于等于开始时间
        if task.start_time:
            if now < task.start_time:
                should_execute = False
                logger.info_db("task_execution", f"任务 {task.name} 未到开始时间，当前时间: {now}, 开始时间: {task.start_time}")
        
        # 如果有结束时间，检查当前时间是否小于等于结束时间
        if should_execute and task.end_time:
            if now > task.end_time:
                should_execute = False
                logger.info_db("task_execution", f"任务 {task.name} 已超过结束时间，当前时间: {now}, 结束时间: {task.end_time}")
        
        return should_execute
    
    def _record_task_start(self, task):
        """
        记录任务开始执行
        
        Args:
            task: 任务对象
            
        Returns:
            datetime: 任务开始执行的时间
        """
        start_time = datetime.now()
        logger.info_db("task_execution", f"任务 {task.name} 开始执行")
        return start_time
    
    def _parse_task_config(self, task):
        """
        解析任务配置
        
        Args:
            task: 任务对象
            
        Returns:
            dict: 解析后的任务配置
        """
        return json.loads(task.config)
    
    def _execute_task_logic(self, task, config):
        """
        执行任务的核心逻辑
        
        Args:
            task: 任务对象
            config: 任务配置
            
        Returns:
            dict: 任务执行结果
        """
        # 获取任务执行器
        executor = self.executor_factory.get_executor(task.task_type)
        if not executor:
            raise ValueError(f"未知的任务类型: {task.task_type}")
        
        # 执行任务
        return executor.execute(config)
    
    def _record_task_result(self, task, start_time, result):
        """
        记录任务执行结果
        
        Args:
            task: 任务对象
            start_time: 任务开始执行时间
            result: 任务执行结果
        """
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds() * 1000  # 转换为毫秒
        
        # 从执行结果中提取信息
        is_success = result.get("success", False)
        
        # 保存任务执行记录到logs表
        status = "success" if is_success else "failed"
        message = f"任务 {task.name} 执行{status}，耗时 {duration:.2f}ms"
        details = str(result)

        # 使用logger记录到数据库
        logger.info_db("task_execution", message, details=details)
        
        logger.info_db("task_execution", f"任务 {task.name} 执行{'成功' if is_success else '失败'}，耗时 {duration:.2f}ms")
    
    def _handle_execution_exception(self, task, error, start_time):
        """
        处理任务执行异常
        
        Args:
            task: 任务对象
            error: 异常对象
            start_time: 任务开始执行时间
        """
        # 记录任务执行失败
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds() * 1000  # 转换为毫秒
        
        # 保存任务执行记录到logs表
        message = f"任务 {task.name} 执行失败，耗时 {duration:.2f}ms"
        details = str(error)
        
        # 使用logger记录到数据库
        logger.error_db("task_execution", message, details=details)
        
        logger.error_db("task_execution", f"任务 {task.name} 执行失败: {error}")
        
        # 创建失败的执行结果
        error_result = {
            "success": False,
            "notify": True,  # 执行失败时需要发送通知
            "variables": {
                "error": str(error)
            }
        }
        
        # 更新报警规则状态
        self.alarm_rule_manager.update_alarm_rules(task, error_result)
        
        # 处理任务通知
        self.notification_handler.handle_task_notification(task, error_result)
    
    def add_task(self, task):
        """
        添加任务到调度器
        
        Args:
            task: 任务对象
        """
        if task.enabled:
            self._add_task_to_scheduler(task)
    
    def update_task(self, task):
        """
        更新调度器中的任务
        
        Args:
            task: 任务对象
        """
        # 先移除旧任务（无论调度器是否初始化，都尝试移除）
        try:
            self.scheduler.remove_job(str(task.id))
        except Exception:
            # 如果任务不存在，忽略异常
            pass
        
        # 如果任务启用，添加新任务
        if task.enabled:
            self._add_task_to_scheduler(task)
    
    def remove_task(self, task_id):
        """
        从调度器中移除任务
        
        Args:
            task_id: 任务ID
        """
        # 尝试移除任务（无论调度器是否初始化，都尝试移除）
        try:
            self.scheduler.remove_job(str(task_id))
        except Exception:
            # 如果任务不存在，忽略异常
            pass
