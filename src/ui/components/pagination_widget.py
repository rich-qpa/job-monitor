# 分页控件组件

from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QPushButton, QLabel, 
                           QComboBox, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon

from .constants import UIConstants
from .style_manager import StyleManager

class PaginationWidget(QWidget):
    """分页控件组件"""
    
    # 分页事件信号
    page_changed = pyqtSignal(int)  # 页码变化
    page_size_changed = pyqtSignal(int)  # 每页条数变化
    
    def __init__(self, current_page=1, total_pages=1, page_size=20, parent=None):
        """
        初始化分页控件
        
        Args:
            current_page: 当前页码
            total_pages: 总页数
            page_size: 每页条数
            parent: 父窗口
        """
        super().__init__(parent)
        self.current_page = current_page
        self.total_pages = total_pages
        self.page_size = page_size
        self.total_items = 0
        
        self.on_page_changed = None
        self.on_page_size_changed = None
        
        self._init_ui()
        self._update_page_info()
        
    def _init_ui(self):
        """初始化UI"""
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(10)
        
        # 首页按钮
        self.first_btn = QPushButton()
        self.first_btn.setIcon(QIcon("res/icons/first.png"))
        self.first_btn.setFixedSize(*UIConstants.SMALL_BUTTON_SIZE)
        self.first_btn.setStyleSheet(StyleManager.get_small_button_style())
        self.first_btn.clicked.connect(self._on_first_page)
        layout.addWidget(self.first_btn)
        
        # 上一页按钮
        self.prev_btn = QPushButton()
        self.prev_btn.setIcon(QIcon("res/icons/prev.png"))
        self.prev_btn.setFixedSize(*UIConstants.SMALL_BUTTON_SIZE)
        self.prev_btn.setStyleSheet(StyleManager.get_small_button_style())
        self.prev_btn.clicked.connect(self._on_prev_page)
        layout.addWidget(self.prev_btn)
        
        # 页码信息
        self.page_info_label = QLabel()
        self.page_info_label.setStyleSheet(StyleManager.get_category_label_style())
        layout.addWidget(self.page_info_label)
        
        # 下一页按钮
        self.next_btn = QPushButton()
        self.next_btn.setIcon(QIcon("res/icons/next.png"))
        self.next_btn.setFixedSize(*UIConstants.SMALL_BUTTON_SIZE)
        self.next_btn.setStyleSheet(StyleManager.get_small_button_style())
        self.next_btn.clicked.connect(self._on_next_page)
        layout.addWidget(self.next_btn)
        
        # 末页按钮
        self.last_btn = QPushButton()
        self.last_btn.setIcon(QIcon("res/icons/last.png"))
        self.last_btn.setFixedSize(*UIConstants.SMALL_BUTTON_SIZE)
        self.last_btn.setStyleSheet(StyleManager.get_small_button_style())
        self.last_btn.clicked.connect(self._on_last_page)
        layout.addWidget(self.last_btn)
        
        layout.addStretch()
        
        # 每页条数标签
        page_size_label = QLabel("每页显示:")
        page_size_label.setStyleSheet(StyleManager.get_category_label_style())
        layout.addWidget(page_size_label)
        
        # 每页条数选择
        self.page_size_combo = QComboBox()
        self.page_size_combo.addItems(["10", "20", "50", "100"])
        self.page_size_combo.setCurrentText(str(self.page_size))
        self.page_size_combo.setStyleSheet(StyleManager.get_combo_box_style())
        self.page_size_combo.setFixedWidth(80)
        self.page_size_combo.currentTextChanged.connect(self._on_page_size_changed)
        layout.addWidget(self.page_size_combo)
        
        # 条数标签
        items_label = QLabel("条")
        items_label.setStyleSheet(StyleManager.get_category_label_style())
        layout.addWidget(items_label)
        
        # 总条数信息
        self.total_info_label = QLabel()
        self.total_info_label.setStyleSheet(StyleManager.get_category_label_style())
        layout.addWidget(self.total_info_label)
        
        self.setLayout(layout)
        self.setStyleSheet("background-color: white; border-top: 1px solid #e1e1e1;")
        
    def _update_page_info(self):
        """更新分页信息"""
        # 更新页码信息
        if self.total_pages > 0:
            self.page_info_label.setText(f"第 {self.current_page} 页 / 共 {self.total_pages} 页")
        else:
            self.page_info_label.setText("第 0 页 / 共 0 页")
            
        # 更新总条数信息
        self.total_info_label.setText(f"共 {self.total_items} 条")
        
        # 更新按钮状态
        self._update_button_states()
        
    def _update_button_states(self):
        """更新按钮状态"""
        # 首页和上一页按钮
        self.first_btn.setEnabled(self.current_page > 1)
        self.prev_btn.setEnabled(self.current_page > 1)
        
        # 末页和下一页按钮
        self.next_btn.setEnabled(self.current_page < self.total_pages)
        self.last_btn.setEnabled(self.current_page < self.total_pages)
        
    def _on_first_page(self):
        """首页按钮点击事件"""
        if self.current_page > 1:
            self.current_page = 1
            self._update_page_info()
            self.page_changed.emit(self.current_page)
            if self.on_page_changed:
                self.on_page_changed(self.current_page)
                
    def _on_prev_page(self):
        """上一页按钮点击事件"""
        if self.current_page > 1:
            self.current_page -= 1
            self._update_page_info()
            self.page_changed.emit(self.current_page)
            if self.on_page_changed:
                self.on_page_changed(self.current_page)
                
    def _on_next_page(self):
        """下一页按钮点击事件"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self._update_page_info()
            self.page_changed.emit(self.current_page)
            if self.on_page_changed:
                self.on_page_changed(self.current_page)
                
    def _on_last_page(self):
        """末页按钮点击事件"""
        if self.current_page < self.total_pages:
            self.current_page = self.total_pages
            self._update_page_info()
            self.page_changed.emit(self.current_page)
            if self.on_page_changed:
                self.on_page_changed(self.current_page)
                
    def _on_page_size_changed(self, text):
        """每页条数变化事件"""
        new_page_size = int(text)
        if new_page_size != self.page_size:
            self.page_size = new_page_size
            self.current_page = 1  # 重置到第一页
            
            # 重新计算总页数
            if self.total_items > 0:
                self.total_pages = (self.total_items + self.page_size - 1) // self.page_size
            else:
                self.total_pages = 1
                
            self._update_page_info()
            self.page_size_changed.emit(self.page_size)
            if self.on_page_size_changed:
                self.on_page_size_changed(self.page_size)
                
    def set_page_info(self, current_page, total_pages, total_items=None):
        """设置分页信息
        
        Args:
            current_page: 当前页码
            total_pages: 总页数
            total_items: 总条数（可选）
        """
        self.current_page = current_page
        self.total_pages = total_pages
        if total_items is not None:
            self.total_items = total_items
            
        self._update_page_info()
        
    def set_total_items(self, total_items):
        """设置总条数
        
        Args:
            total_items: 总条数
        """
        self.total_items = total_items
        
        # 重新计算总页数
        if total_items > 0:
            self.total_pages = (total_items + self.page_size - 1) // total_items
            if self.total_pages < 1:
                self.total_pages = 1
        else:
            self.total_pages = 1
            
        # 确保当前页码有效
        if self.current_page > self.total_pages:
            self.current_page = self.total_pages
        if self.current_page < 1:
            self.current_page = 1
            
        self._update_page_info()
        
    def set_on_page_changed_callback(self, callback):
        """设置页码变化回调
        
        Args:
            callback: 回调函数，参数为页码
        """
        self.on_page_changed = callback
        
    def set_on_page_size_changed_callback(self, callback):
        """设置每页条数变化回调
        
        Args:
            callback: 回调函数，参数为每页条数
        """
        self.on_page_size_changed = callback
        
    def get_current_page(self):
        """获取当前页码"""
        return self.current_page
        
    def get_page_size(self):
        """获取每页条数"""
        return self.page_size
        
    def get_total_pages(self):
        """获取总页数"""
        return self.total_pages