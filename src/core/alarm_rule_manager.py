#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报警规则管理器
负责处理与报警规则相关的逻辑
"""

import json
from datetime import datetime
from src.utils.logger import logger
from src.utils.condition_evaluator import evaluate_condition_groups, evaluate_el_like_expression


class AlarmRuleManager:
    """
    报警规则管理器类
    负责处理与报警规则相关的逻辑
    """
    
    def __init__(self, db_manager):
        """
        初始化报警规则管理器
        
        Args:
            db_manager: 数据库管理器实例
        """
        self.db_manager = db_manager
    
    def update_alarm_rules(self, task, result):
        """
        更新报警规则状态
        
        Args:
            task: 任务对象
            result: 任务执行结果
        """
        # 获取与任务关联的所有报警规则
        alarm_rules = self.db_manager.alarm_rule_dao.get_by_task_id(task.id)
        
        # 从执行结果中提取信息
        is_success = result.get("success", False)
        
        # 遍历每条报警规则，单独判断其状态
        for alarm_rule in alarm_rules:
            update_data = {}
            
            # 合并变量到执行结果，用于条件判断
            result_with_variables = self._merge_alarm_rule_variables(alarm_rule, result.copy())
            
            # 判断是否需要报警
            need_alarm = not is_success
            
            # 如果有条件组，根据条件组判断是否需要报警
            condition_groups = json.loads(alarm_rule.condition_groups)
            if condition_groups:
                try:
                    # 处理条件组，支持基于字段、操作符和值的条件判断
                    all_groups_met = True
                    
                    for group in condition_groups:
                        group_operator = group.get("group_operator", "and")
                        group_conditions = group.get("conditions", [])
                        
                        if not group_conditions:
                            continue
                        
                        # 评估组内的每个条件
                        condition_results = []
                        for condition in group_conditions:
                            # 检查条件格式
                            if "expression" in condition:
                                # 直接使用表达式评估
                                expression = condition.get("expression", "False")
                                expr_result = evaluate_el_like_expression(expression, result_with_variables)
                                condition_results.append(expr_result)
                            else:
                                # 基于字段、操作符和值的条件判断
                                field = condition.get("field", "")
                                operator = condition.get("operator", "")
                                value = condition.get("value", "")
                                
                                # 从结果中获取字段值
                                field_value = result_with_variables
                                for part in field.split("."):
                                    if isinstance(field_value, dict) and part in field_value:
                                        field_value = field_value[part]
                                    else:
                                        field_value = None
                                        break
                                
                                # 执行条件判断
                                condition_result = False
                                if field_value is not None:
                                    if operator == "contains":
                                        condition_result = value in str(field_value)
                                    elif operator == "equals":
                                        condition_result = str(field_value) == str(value)
                                    elif operator == "not_equals":
                                        condition_result = str(field_value) != str(value)
                                    elif operator == "greater_than":
                                        try:
                                            condition_result = float(field_value) > float(value)
                                        except (ValueError, TypeError):
                                            condition_result = False
                                    elif operator == "less_than":
                                        try:
                                            condition_result = float(field_value) < float(value)
                                        except (ValueError, TypeError):
                                            condition_result = False
                                    elif operator == "greater_than_or_equal":
                                        try:
                                            condition_result = float(field_value) >= float(value)
                                        except (ValueError, TypeError):
                                            condition_result = False
                                    elif operator == "less_than_or_equal":
                                        try:
                                            condition_result = float(field_value) <= float(value)
                                        except (ValueError, TypeError):
                                            condition_result = False
                                
                                condition_results.append(condition_result)
                        
                        # 根据组内运算符计算组结果
                        if group_operator == "and":
                            group_result = all(condition_results)
                        else:  # or
                            group_result = any(condition_results)
                        
                        # 组间默认使用and连接
                        all_groups_met = all_groups_met and group_result
                    
                    need_alarm = need_alarm and all_groups_met
                except Exception as e:
                    logger.error_db("alarm", f"评估报警规则 {alarm_rule.name} 条件组失败: {e}")
                    # 条件评估失败时，默认根据任务执行结果判断
                    need_alarm = not is_success
            
            if need_alarm:
                # 需要报警
                if alarm_rule.alarm_status != "alarm":
                    update_data["alarm_status"] = "alarm"
                    update_data["last_alert_at"] = datetime.now()
                    logger.info_db("alarm", f"任务 {task.name} 执行结果触发报警，报警规则 {alarm_rule.name} 状态已更新为告警")
            else:
                # 不需要报警，恢复为正常状态
                if alarm_rule.alarm_status != "normal":
                    update_data["alarm_status"] = "normal"
                    logger.info_db("alarm", f"任务 {task.name} 执行结果正常，报警规则 {alarm_rule.name} 状态已更新为正常")
                    
                    # 对于自动抑制类型的报警规则，当不需要报警时，解除抑制状态
                    if alarm_rule.suppression_type == "auto" and alarm_rule.suppressed:
                        update_data["suppressed"] = False
                        logger.info_db("alarm", f"报警规则 {alarm_rule.name} 已解除抑制状态")
            
            # 如果有需要更新的数据，执行更新
            if update_data:
                self.db_manager.alarm_rule_dao.update(
                    alarm_rule.id,
                    **update_data
                )
    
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
