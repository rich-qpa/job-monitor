#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通知处理器
负责处理与通知发送相关的逻辑
"""

import json
from datetime import datetime
from src.utils.logger import logger
from src.utils.condition_evaluator import evaluate_condition_groups


class NotificationHandler:
    """
    通知处理器类
    负责处理与通知发送相关的逻辑
    """
    
    def __init__(self, db_manager, notification_sender_factory):
        """
        初始化通知处理器
        
        Args:
            db_manager: 数据库管理器实例
            notification_sender_factory: 通知发送器工厂实例
        """
        self.db_manager = db_manager
        self.notification_sender_factory = notification_sender_factory
    
    def handle_task_notification(self, task, result):
        """
        处理任务通知的主方法
        
        Args:
            task: 任务对象
            result: 任务执行结果
        """
        try:
            # 1. 获取与任务关联的所有报警规则
            alarm_rules = self._get_alarm_rules_for_task(task)
            
            logger.info_db("notification", f"处理任务通知，任务: {task.name}，关联报警规则数量: {len(alarm_rules)}")
            
            # 2. 遍历所有报警规则
            for alarm_rule in alarm_rules:
                self._process_alarm_rule_for_notification(task, result, alarm_rule)
                
        except Exception as e:
            logger.error_db("notification", f"处理任务通知失败: {e}")
    
    def _get_alarm_rules_for_task(self, task):
        """
        获取与任务关联的所有报警规则
        
        Args:
            task: 任务对象
            
        Returns:
            list: 报警规则列表
        """
        return self.db_manager.alarm_rule_dao.get_by_task_id(task.id)
    
    def _process_alarm_rule_for_notification(self, task, result, alarm_rule):
        """
        处理单个报警规则的通知
        
        Args:
            task: 任务对象
            result: 任务执行结果
            alarm_rule: 报警规则对象
        """
        logger.info_db("notification", f"检查报警规则: {alarm_rule.name}，抑制状态: {alarm_rule.suppressed}")
        
        # 检查报警规则是否处于抑制状态
        if not alarm_rule.suppressed:
            # 获取关联的所有通知
            notifications = self.db_manager.alarm_rule_dao.get_notifications(alarm_rule.id)
            
            logger.info_db("notification", f"报警规则 {alarm_rule.name} 关联的通知数量: {len(notifications)}")
            
            if notifications:
                # 合并变量到执行结果
                result_with_variables = self._merge_alarm_rule_variables(alarm_rule, result)
                
                # 判断是否需要发送通知
                if self._should_send_notification(alarm_rule, result_with_variables):
                    # 遍历所有关联的通知，逐个发送
                    for notification in notifications:
                        logger.info_db("notification", f"发送通知，任务: {task.name}，通知名称: {notification.name}")
                        # 发送通知
                        self._send_notification(notification, task, result_with_variables)
                    
                    # 更新报警规则状态
                    self._update_alarm_rule_after_notification(alarm_rule)
                else:
                    logger.info_db("notification", f"不满足发送条件，跳过通知发送，任务: {task.name}")
        else:
            logger.info_db("notification", f"报警规则 {alarm_rule.name} 处于抑制状态，跳过通知发送")
    
    def _merge_alarm_rule_variables(self, alarm_rule, result):
        """
        合并报警规则变量到执行结果中
        
        Args:
            alarm_rule: 报警规则对象
            result: 任务执行结果
            
        Returns:
            dict: 合并后的执行结果
        """
        # 解析报警规则中的变量
        rule_variables = json.loads(alarm_rule.variables)
        # 将规则变量合并到执行结果中
        result_with_variables = result.copy()
        # 确保result_with_variables中有variables键
        if "variables" not in result_with_variables:
            result_with_variables["variables"] = {}
        # 将报警规则变量合并到result_with_variables["variables"]中
        result_with_variables["variables"].update(rule_variables)
        
        return result_with_variables
    
    def _should_send_notification(self, alarm_rule, result):
        """
        判断是否需要发送通知
        
        Args:
            alarm_rule: 报警规则对象
            result: 合并变量后的执行结果
            
        Returns:
            bool: 是否需要发送通知
        """
        # 从执行结果中提取信息
        is_success = result.get("success", False)
        need_notify = result.get("notify", False)
        
        # 解析条件组
        condition_groups = json.loads(alarm_rule.condition_groups)
        
        # 决定是否需要报警（与_update_alarm_rules方法的逻辑保持一致）
        need_alarm = not is_success
        if condition_groups:
            try:
                # 评估条件组
                condition_met = evaluate_condition_groups(condition_groups, result)
                # 根据need_alarm和条件组的and结果判断
                need_alarm = need_alarm and condition_met
            except Exception as e:
                logger.error("notification", f"评估条件组失败: {e}")
                # 条件评估失败时，默认根据任务执行结果判断
                need_alarm = not is_success
        
        # 只有在需要报警的情况下，才考虑发送通知
        should_send = False
        if need_alarm:
            should_send = need_notify
        
        return should_send
    
    def _update_alarm_rule_after_notification(self, alarm_rule):
        """
        发送通知后更新报警规则状态
        
        Args:
            alarm_rule: 报警规则对象
        """
        # 构建更新数据
        update_data = {
            "alarm_status": "alarm",
            "last_alert_at": datetime.now()
        }
        
        # 对于自动抑制类型的报警规则，发送通知后设置为抑制状态
        if alarm_rule.suppression_type == "auto" and not alarm_rule.suppressed:
            update_data["suppressed"] = True
            logger.info_db("notification", f"报警规则 {alarm_rule.name} 为自动抑制类型，发送通知后已设置为抑制状态")
        
        # 更新报警规则
        self.db_manager.alarm_rule_dao.update(
            alarm_rule.id,
            **update_data
        )
        logger.info_db("notification", f"报警规则 {alarm_rule.name} 状态已更新为告警")
    
    def _send_notification(self, notification, task, result):
        """
        发送通知
        
        Args:
            notification: 通知对象
            task: 任务对象
            result: 任务执行结果
        """
        try:
            # 获取通知发送器
            notification_type = notification.notification_type
            logger.info_db("notification", f"获取通知发送器，类型: {notification_type}")
            
            sender = self.notification_sender_factory.get_sender(notification_type)
            logger.info_db("notification", f"获取通知发送器成功，发送器类型: {type(sender).__name__}")
            
            # 发送通知
            logger.info_db("notification", f"开始发送通知，任务: {task.name}，通知名称: {notification.name}")
            success = sender.send(notification, task, result)
            logger.info_db("notification", f"通知发送完成，任务: {task.name}，结果: {'成功' if success else '失败'}", details=str(result))
        except Exception as e:
            logger.error_db("notification", f"发送通知失败，任务: {task.name}，错误: {e}", details=str(result))
