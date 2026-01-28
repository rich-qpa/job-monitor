#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
任务配置策略
提供不同任务类型的配置管理策略
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from PyQt5.QtWidgets import QWidget, QFormLayout, QVBoxLayout, QGroupBox
from qfluentwidgets import LineEdit, SpinBox, PlainTextEdit, CaptionLabel

from src.utils.i18n import tr
from src.ui.components.ui_factory import ComponentFactory, FormLayoutFactory


class TaskConfigStrategy(ABC):
    """
    任务配置策略基类
    定义任务配置的通用接口
    """
    
    def __init__(self):
        """初始化策略"""
        self.config_group = None
        self.config_data = {}
    
    @abstractmethod
    def get_task_type(self) -> str:
        """
        获取任务类型
        
        Returns:
            str: 任务类型名称
        """
        pass
    
    @abstractmethod
    def create_config_ui(self, parent: QWidget) -> QWidget:
        """
        创建配置UI
        
        Args:
            parent: 父控件
            
        Returns:
            QWidget: 配置控件
        """
        pass
    
    @abstractmethod
    def get_config_data(self) -> Dict[str, Any]:
        """
        获取配置数据
        
        Returns:
            Dict[str, Any]: 配置数据字典
        """
        pass
    
    @abstractmethod
    def set_config_data(self, config_data: Dict[str, Any]) -> None:
        """
        设置配置数据
        
        Args:
            config_data: 配置数据字典
        """
        pass
    
    @abstractmethod
    def validate_config(self) -> Optional[str]:
        """
        验证配置数据
        
        Returns:
            Optional[str]: 错误信息，如果验证通过返回None
        """
        pass
    
    def show_config(self) -> None:
        """显示配置组"""
        if self.config_group:
            self.config_group.show()
    
    def hide_config(self) -> None:
        """隐藏配置组"""
        if self.config_group:
            self.config_group.hide()


class IPConfigStrategy(TaskConfigStrategy):
    """IP检测任务配置策略"""
    
    def __init__(self):
        """初始化IP配置策略"""
        super().__init__()
        self.ip_edit = None
        self.max_delay_spin = None
    
    def get_task_type(self) -> str:
        """获取任务类型"""
        return tr("IP检测")
    
    def create_config_ui(self, parent: QWidget) -> QWidget:
        """创建配置UI"""
        self.config_group = QGroupBox(tr("IP检测配置"))
        layout = QFormLayout(self.config_group)
        
        # IP地址输入
        self.ip_edit = ComponentFactory.create_line_edit(tr("例如: 192.168.1.1"), 200)
        ip_label, _ = FormLayoutFactory.create_labeled_input(tr("IP地址"), "", 200)
        layout.addRow(ip_label, self.ip_edit)
        
        # 最大延迟
        self.max_delay_spin = ComponentFactory.create_spin_box(100, 5000, 1000, 120)
        delay_label, _ = FormLayoutFactory.create_labeled_input(tr("最大延迟(毫秒)"), "", 120)
        layout.addRow(delay_label, self.max_delay_spin)
        
        return self.config_group
    
    def get_config_data(self) -> Dict[str, Any]:
        """获取配置数据"""
        return {
            "ip": self.ip_edit.text(),
            "max_delay": self.max_delay_spin.value()
        }
    
    def set_config_data(self, config_data: Dict[str, Any]) -> None:
        """设置配置数据"""
        if "ip" in config_data:
            self.ip_edit.setText(config_data["ip"])
        if "max_delay" in config_data:
            self.max_delay_spin.setValue(config_data["max_delay"])
    
    def validate_config(self) -> Optional[str]:
        """验证配置数据"""
        import re
        
        ip_text = self.ip_edit.text().strip()
        if not ip_text:
            return tr("请输入IP地址")
        
        # 简单的IP地址格式验证
        pattern = r'^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
        if not re.match(pattern, ip_text):
            return tr("请输入有效的IP地址")
        
        return None


class IPortConfigStrategy(TaskConfigStrategy):
    """IPort检测任务配置策略"""
    
    def __init__(self):
        """初始化IPort配置策略"""
        super().__init__()
        self.ip_edit = None
        self.port_spin = None
        self.max_delay_spin = None
    
    def get_task_type(self) -> str:
        """获取任务类型"""
        return tr("IPort检测")
    
    def create_config_ui(self, parent: QWidget) -> QWidget:
        """创建配置UI"""
        self.config_group = QGroupBox(tr("IPort检测配置"))
        layout = QFormLayout(self.config_group)
        
        # IP地址输入
        self.ip_edit = ComponentFactory.create_line_edit(tr("例如: 192.168.1.1"), 200)
        ip_label, _ = FormLayoutFactory.create_labeled_input(tr("IP地址"), "", 200)
        layout.addRow(ip_label, self.ip_edit)
        
        # 端口号
        self.port_spin = ComponentFactory.create_spin_box(1, 65535, 80, 120)
        port_label, _ = FormLayoutFactory.create_labeled_input(tr("端口号"), "", 120)
        layout.addRow(port_label, self.port_spin)
        
        # 最大延迟
        self.max_delay_spin = ComponentFactory.create_spin_box(100, 5000, 1000, 120)
        delay_label, _ = FormLayoutFactory.create_labeled_input(tr("最大延迟(毫秒)"), "", 120)
        layout.addRow(delay_label, self.max_delay_spin)
        
        return self.config_group
    
    def get_config_data(self) -> Dict[str, Any]:
        """获取配置数据"""
        return {
            "ip": self.ip_edit.text(),
            "port": self.port_spin.value(),
            "max_delay": self.max_delay_spin.value()
        }
    
    def set_config_data(self, config_data: Dict[str, Any]) -> None:
        """设置配置数据"""
        if "ip" in config_data:
            self.ip_edit.setText(config_data["ip"])
        if "port" in config_data:
            self.port_spin.setValue(config_data["port"])
        if "max_delay" in config_data:
            self.max_delay_spin.setValue(config_data["max_delay"])
    
    def validate_config(self) -> Optional[str]:
        """验证配置数据"""
        import re
        
        ip_text = self.ip_edit.text().strip()
        if not ip_text:
            return tr("请输入IP地址")
        
        # IP地址格式验证
        pattern = r'^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
        if not re.match(pattern, ip_text):
            return tr("请输入有效的IP地址")
        
        return None


class ScriptConfigStrategy(TaskConfigStrategy):
    """执行脚本任务配置策略"""
    
    def __init__(self):
        """初始化脚本配置策略"""
        super().__init__()
        self.method_name_edit = None
        self.script_edit = None
    
    def get_task_type(self) -> str:
        """获取任务类型"""
        return tr("执行脚本")
    
    def create_config_ui(self, parent: QWidget) -> QWidget:
        """创建配置UI"""
        self.config_group = QGroupBox(tr("执行脚本配置"))
        layout = QVBoxLayout(self.config_group)
        
        # 方法名输入
        self.method_name_edit = ComponentFactory.create_line_edit(tr("可选，要执行的方法名"), 300)
        method_label, _ = FormLayoutFactory.create_labeled_input(tr("方法名"), "", 300)
        layout.addWidget(method_label)
        layout.addWidget(self.method_name_edit)
        
        # 脚本内容
        self.script_edit = PlainTextEdit()
        self.script_edit.setPlaceholderText(tr("请输入Python脚本"))
        self.script_edit.setMinimumHeight(150)
        script_label, _ = FormLayoutFactory.create_labeled_input(tr("脚本内容"), "", 300)
        layout.addWidget(script_label)
        layout.addWidget(self.script_edit)
        
        return self.config_group
    
    def get_config_data(self) -> Dict[str, Any]:
        """获取配置数据"""
        return {
            "script": self.script_edit.toPlainText(),
            "method_name": self.method_name_edit.text().strip()
        }
    
    def set_config_data(self, config_data: Dict[str, Any]) -> None:
        """设置配置数据"""
        if "script" in config_data:
            self.script_edit.setPlainText(config_data["script"])
        if "method_name" in config_data:
            self.method_name_edit.setText(config_data["method_name"])
    
    def validate_config(self) -> Optional[str]:
        """验证配置数据"""
        script_text = self.script_edit.toPlainText().strip()
        if not script_text:
            return tr("请输入Python脚本")
        
        return None


class TaskConfigManager:
    """
    任务配置管理器
    统一管理不同任务类型的配置策略
    """
    
    def __init__(self):
        """初始化配置管理器"""
        self.strategies = {
            tr("IP检测"): IPConfigStrategy(),
            tr("IPort检测"): IPortConfigStrategy(),
            tr("执行脚本"): ScriptConfigStrategy()
        }
        self.current_strategy = None
    
    def get_strategy(self, task_type: str) -> Optional[TaskConfigStrategy]:
        """
        获取指定任务类型的策略
        
        Args:
            task_type: 任务类型
            
        Returns:
            Optional[TaskConfigStrategy]: 策略实例，如果不存在返回None
        """
        return self.strategies.get(task_type)
    
    def get_all_task_types(self) -> List[str]:
        """
        获取所有任务类型
        
        Returns:
            List[str]: 任务类型列表
        """
        return list(self.strategies.keys())
    
    def set_current_strategy(self, task_type: str) -> bool:
        """
        设置当前策略
        
        Args:
            task_type: 任务类型
            
        Returns:
            bool: 是否设置成功
        """
        strategy = self.get_strategy(task_type)
        if strategy:
            self.current_strategy = strategy
            return True
        return False
    
    def get_current_strategy(self) -> Optional[TaskConfigStrategy]:
        """
        获取当前策略
        
        Returns:
            Optional[TaskConfigStrategy]: 当前策略实例
        """
        return self.current_strategy
    
    def create_all_config_uis(self, parent: QWidget) -> Dict[str, QWidget]:
        """
        创建所有配置UI
        
        Args:
            parent: 父控件
            
        Returns:
            Dict[str, QWidget]: 任务类型到配置UI的映射
        """
        config_uis = {}
        for task_type, strategy in self.strategies.items():
            config_ui = strategy.create_config_ui(parent)
            config_uis[task_type] = config_ui
            # 初始时隐藏所有配置
            strategy.hide_config()
        
        return config_uis
    
    def switch_strategy(self, task_type: str, parent: QWidget) -> Optional[QWidget]:
        """
        切换策略并返回对应的配置UI
        
        Args:
            task_type: 任务类型
            parent: 父控件
            
        Returns:
            Optional[QWidget]: 配置UI，如果切换失败返回None
        """
        # 隐藏当前策略
        if self.current_strategy:
            self.current_strategy.hide_config()
        
        # 设置新策略
        if self.set_current_strategy(task_type):
            # 显示新策略
            self.current_strategy.show_config()
            return self.current_strategy.config_group
        
        return None