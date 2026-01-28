#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
条件表达式评估工具
用于评估报警规则中的条件组和表达式
"""

import types


class SafeNamespace(types.SimpleNamespace):
    """
    支持安全访问的命名空间类，当访问不存在的属性时返回 None
    """
    def __getattr__(self, name):
        """
        获取属性值，不存在时返回 None
        
        Args:
            name: 属性名
            
        Returns:
            属性值或 None
        """
        return None


def dict_to_namespace(d):
    """
    递归地将字典转换为支持安全点访问的 SafeNamespace 对象。
    
    Args:
        d: 要转换的字典或值
        
    Returns:
        SafeNamespace: 转换后的对象，如果不是字典则返回原始值
    """
    if isinstance(d, dict):
        # 递归转换字典的每个值
        namespace_dict = {}
        for k, v in d.items():
            converted_value = dict_to_namespace(v)
            namespace_dict[k] = converted_value
        return SafeNamespace(**namespace_dict)
    elif isinstance(d, list):
        # 递归转换列表中的每个元素
        return [dict_to_namespace(item) for item in d]
    else:
        # 其他类型直接返回
        return d


def evaluate_el_like_expression(expression, context_dict):
    """
    评估类似 EL 的表达式，使用给定的字典作为上下文。
    
    Args:
        expression (str): 要评估的表达式，例如 "user.age > 18"。
        context_dict (dict): 上下文字典，例如 {'user': {'age': 20}}。
    
    Returns:
        bool: 评估结果（假设表达式返回布尔值）。
    
    Raises:
        ValueError: 如果结果不是布尔值。
    """
    # 将字典转换为支持点访问的对象
    ns = dict_to_namespace(context_dict)
    
    # 使用安全的 eval：限制全局作用域，只注入上下文
    safe_globals = {"__builtins__": {}}
    locals_dict = vars(ns)
    
    try:
        result = eval(expression, safe_globals, locals_dict)
        if not isinstance(result, bool):
            raise ValueError("表达式应返回布尔值")
        return result
    except AttributeError as e:
        # 当访问不存在的属性时，返回 False
        # 例如：variables.method_result.status == 'success'，如果method_result是None或不存在
        return False
    except Exception as e:
        raise ValueError(f"评估表达式失败: {e}")


def evaluate_condition_groups(condition_groups, context_dict):
    """
    评估条件组，支持组内和组间的逻辑关系。
    
    Args:
        condition_groups (list): 条件组列表，格式如下：
            [
                {
                    "group_operator": "and",  # 组内条件的逻辑运算符，可选值：and, or
                    "conditions": [
                        {
                            "expression": "variables.ip == '127.0.0.1' and variables.max_delay > 500"  # 条件表达式
                        }
                    ]
                },
                {
                    "group_operator": "or",
                    "conditions": [
                        {
                            "expression": "variables.status_code == 500 or variables.error != ''"  # 条件表达式
                        }
                    ]
                }
            ]
        context_dict (dict): 上下文字典，包含要注入到表达式中的变量
        
    Returns:
        bool: 评估结果，所有条件组评估结果的逻辑运算结果
    """
    if not condition_groups:
        return True  # 没有条件组时默认返回True
    
    group_results = []
    
    # 评估每个条件组
    for group in condition_groups:
        group_operator = group.get("group_operator", "and")
        conditions = group.get("conditions", [])
        
        if not conditions:
            group_results.append(True)  # 空条件组默认返回True
            continue
        
        # 评估组内的每个条件
        condition_results = []
        for condition in conditions:
            expression = condition.get("expression", "False")  # 默认为False
            try:
                result = evaluate_el_like_expression(expression, context_dict)
                condition_results.append(result)
            except Exception as e:
                # 表达式评估失败时默认返回False
                condition_results.append(False)
        
        # 根据组内运算符计算组结果
        if group_operator == "and":
            group_result = all(condition_results)
        else:  # or
            group_result = any(condition_results)
        
        group_results.append(group_result)
    
    # 组间默认使用and连接
    group_connector = condition_groups[0].get("group_connector", "and") if condition_groups else "and"
    if group_connector == "and":
        return all(group_results)
    else:  # or
        return any(group_results)
