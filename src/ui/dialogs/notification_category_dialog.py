#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通知分类管理对话框
"""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QDialog, QListWidgetItem
from qfluentwidgets import (
    CardWidget, TitleLabel, SubtitleLabel, PushButton, 
    LineEdit, ListWidget
)

from src.database.db_manager import DatabaseManager
from src.utils.logger import logger
from src.utils.i18n import tr
from src.utils.ui_utils import create_message_box


class CategoryDialog(QDialog):
    """
    通知分类管理对话框
    """
    
    def __init__(self, parent=None):
        """
        初始化通知分类管理对话框
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        
        # 设置对话框属性
        self.setWindowTitle(tr("通知分类管理"))
        self.setFixedSize(500, 600)
        
        # 初始化数据库管理器
        self.db_manager = DatabaseManager.get_instance()
        
        # 初始化UI组件
        self._init_ui()
        
        # 加载分类列表
        self._load_categories()
    
    def _init_ui(self):
        """
        初始化UI组件
        """
        # 主布局
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(20)
        
        # 页面标题
        self.title = TitleLabel(tr("通知分类管理"))
        self.main_layout.addWidget(self.title)
        
        # 页面描述
        self.desc = SubtitleLabel(tr("管理通知的分类，用于组织和区分不同类型的通知"))
        self.main_layout.addWidget(self.desc)
        
        # 添加分类卡片
        self.add_category_card = CardWidget()
        self.add_category_layout = QHBoxLayout(self.add_category_card)
        self.add_category_layout.setContentsMargins(20, 20, 20, 20)
        self.add_category_layout.setSpacing(16)
        
        # 分类类型输入
        self.type_edit = LineEdit()
        self.type_edit.setPlaceholderText(tr("分类类型"))
        self.add_category_layout.addWidget(self.type_edit)
        
        # 分类名称输入
        self.name_edit = LineEdit()
        self.name_edit.setPlaceholderText(tr("分类名称"))
        self.add_category_layout.addWidget(self.name_edit)
        
        # 添加按钮
        self.add_button = PushButton(tr("添加"))
        self.add_button.clicked.connect(self._on_add_category)
        self.add_category_layout.addWidget(self.add_button)
        
        self.main_layout.addWidget(self.add_category_card)
        
        # 分类列表卡片
        self.categories_card = CardWidget()
        self.categories_layout = QVBoxLayout(self.categories_card)
        self.categories_layout.setContentsMargins(20, 20, 20, 20)
        self.categories_layout.setSpacing(16)
        
        # 列表标题
        self.list_title = SubtitleLabel(tr("分类列表"))
        self.categories_layout.addWidget(self.list_title)
        
        # 分类列表
        self.categories_list = ListWidget()
        self.categories_layout.addWidget(self.categories_list)
        
        # 操作按钮布局
        self.buttons_layout = QHBoxLayout()
        self.buttons_layout.setSpacing(16)
        
        # 删除按钮
        self.delete_button = PushButton(tr("删除"))
        self.delete_button.clicked.connect(self._on_delete_category)
        self.buttons_layout.addWidget(self.delete_button)
        
        self.buttons_layout.addStretch()
        
        # 关闭按钮
        self.close_button = PushButton(tr("关闭"))
        self.close_button.clicked.connect(self.accept)
        self.buttons_layout.addWidget(self.close_button)
        
        self.categories_layout.addLayout(self.buttons_layout)
        
        self.main_layout.addWidget(self.categories_card)
    
    def _load_categories(self):
        """
        从数据库加载分类列表并显示在ListWidget中
        """
        try:
            # 清空列表
            self.categories_list.clear()
            
            # 加载所有分类
            categories = self.db_manager.category_dao.get_all()
            
            # 添加列表项
            for category in categories:
                item = QListWidgetItem(f"{category.type} - {category.name}")
                item.setData(Qt.UserRole, category.id)
                self.categories_list.addItem(item)
            
            logger.info("notification", tr("加载通知分类列表成功"))
        except Exception as e:
            logger.error_db("notification", f"{tr('加载通知分类列表失败')}: {e}")
    
    def _on_add_category(self):
        """
        添加分类按钮点击事件
        """
        try:
            # 获取输入值
            category_type = self.type_edit.text().strip()
            category_name = self.name_edit.text().strip()
            
            # 验证输入
            if not category_type or not category_name:
                msg_box = create_message_box(tr("警告"), tr("分类类型和名称不能为空"), self, "warning")
                msg_box.exec_()
                return
            
            # 检查相同type下是否已存在同名分类
            existing_categories = self.db_manager.category_dao.get_by_type(category_type)
            for existing in existing_categories:
                if existing['name'] == category_name:
                    msg_box = create_message_box(tr("警告"), tr("该分类类型下已存在同名分类"), self, "warning")
                    msg_box.exec_()
                    return
            
            # 创建新分类
            self.db_manager.category_dao.create(
                type=category_type,
                name=category_name
            )
            
            # 清空输入框
            self.type_edit.clear()
            self.name_edit.clear()
            
            # 重新加载分类列表
            self._load_categories()
            
            logger.info_db("notification", f"添加通知分类成功: {category_name}")
        except Exception as e:
            logger.error_db("notification", f"{tr('添加通知分类失败')}: {e}")
            msg_box = create_message_box(tr("错误"), f"{tr('添加通知分类失败')}: {e}", self, "error")
            msg_box.exec_()
    
    def _on_delete_category(self):
        """
        删除分类按钮点击事件
        """
        try:
            # 获取选中的项
            selected_items = self.categories_list.selectedItems()
            if not selected_items:
                msg_box = create_message_box(tr("警告"), tr("请选择要删除的分类"), self, "warning")
                msg_box.exec_()
                return
            
            # 获取分类ID
            category_id = selected_items[0].data(Qt.UserRole)
            
            # 删除分类
            self.db_manager.category_dao.delete(category_id)
            
            # 重新加载分类列表
            self._load_categories()
            
            logger.info_db("notification", f"删除通知分类成功: ID={category_id}")
        except Exception as e:
            logger.error_db("notification", f"{tr('删除通知分类失败')}: {e}")
            msg_box = create_message_box(tr("错误"), f"{tr('删除通知分类失败')}: {e}", self, "error")
            msg_box.exec_()
