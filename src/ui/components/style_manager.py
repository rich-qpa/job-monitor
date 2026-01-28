# 样式管理器

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
from .constants import UIConstants

class StyleManager:
    """UI样式管理器"""
    
    @staticmethod
    def get_tool_button_style():
        """获取工具按钮样式"""
        return f"""
            QPushButton {{
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 3px;
                padding: 2px;
                min-width: {UIConstants.BUTTON_SIZE[0]}px;
                min-height: {UIConstants.BUTTON_SIZE[1]}px;
            }}
            QPushButton:hover {{
                background-color: {UIConstants.SECONDARY_COLOR};
                border-color: {UIConstants.BORDER_COLOR};
            }}
            QPushButton:pressed {{
                background-color: {UIConstants.PRIMARY_COLOR};
                border-color: {UIConstants.PRIMARY_COLOR};
            }}
            QPushButton:disabled {{
                background-color: transparent;
                border-color: transparent;
            }}
        """
    
    @staticmethod
    def get_small_button_style():
        """获取小按钮样式"""
        return f"""
            QPushButton {{
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 2px;
                padding: 1px;
                min-width: {UIConstants.SMALL_BUTTON_SIZE[0]}px;
                min-height: {UIConstants.SMALL_BUTTON_SIZE[1]}px;
            }}
            QPushButton:hover {{
                background-color: {UIConstants.SECONDARY_COLOR};
                border-color: {UIConstants.BORDER_COLOR};
            }}
            QPushButton:pressed {{
                background-color: {UIConstants.PRIMARY_COLOR};
                border-color: {UIConstants.PRIMARY_COLOR};
            }}
        """
    
    @staticmethod
    def get_category_label_style():
        """获取分类标签样式"""
        return f"""
            QLabel {{
                color: {UIConstants.TEXT_COLOR};
                font-size: {UIConstants.DEFAULT_FONT_SIZE}pt;
                padding: 2px;
            }}
        """
    
    @staticmethod
    def get_list_widget_style():
        """获取列表控件样式"""
        return f"""
            QListWidget {{
                background-color: white;
                border: 1px solid {UIConstants.BORDER_COLOR};
                border-radius: 3px;
                outline: none;
            }}
            QListWidget::item {{
                padding: 5px;
                border-bottom: 1px solid {UIConstants.BORDER_COLOR};
            }}
            QListWidget::item:selected {{
                background-color: {UIConstants.PRIMARY_COLOR};
                color: white;
            }}
            QListWidget::item:hover {{
                background-color: {UIConstants.SECONDARY_COLOR};
            }}
        """
    
    @staticmethod
    def get_table_widget_style():
        """获取表格控件样式"""
        return f"""
            QTableWidget {{
                background-color: white;
                border: 1px solid {UIConstants.BORDER_COLOR};
                border-radius: 3px;
                gridline-color: {UIConstants.BORDER_COLOR};
                selection-background-color: {UIConstants.PRIMARY_COLOR};
                selection-color: white;
            }}
            QTableWidget::item {{
                padding: 5px;
            }}
            QHeaderView::section {{
                background-color: {UIConstants.SECONDARY_COLOR};
                border: 1px solid {UIConstants.BORDER_COLOR};
                padding: 5px;
                font-weight: bold;
            }}
        """
    
    @staticmethod
    def get_line_edit_style():
        """获取输入框样式"""
        return f"""
            QLineEdit {{
                background-color: white;
                border: 1px solid {UIConstants.BORDER_COLOR};
                border-radius: 3px;
                padding: 5px;
                font-size: {UIConstants.DEFAULT_FONT_SIZE}pt;
            }}
            QLineEdit:focus {{
                border-color: {UIConstants.PRIMARY_COLOR};
                outline: none;
            }}
        """
    
    @staticmethod
    def get_combo_box_style():
        """获取下拉框样式"""
        return f"""
            QComboBox {{
                background-color: white;
                border: 1px solid {UIConstants.BORDER_COLOR};
                border-radius: 3px;
                padding: 5px;
                font-size: {UIConstants.DEFAULT_FONT_SIZE}pt;
                min-width: 80px;
            }}
            QComboBox:focus {{
                border-color: {UIConstants.PRIMARY_COLOR};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {UIConstants.TEXT_COLOR};
            }}
        """
    
    @staticmethod
    def get_group_box_style():
        """获取分组框样式"""
        return f"""
            QGroupBox {{
                font-weight: bold;
                border: 2px solid {UIConstants.BORDER_COLOR};
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-size: {UIConstants.DEFAULT_FONT_SIZE}pt;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }}
        """
    
    @staticmethod
    def get_default_font():
        """获取默认字体"""
        font = QFont()
        font.setPointSize(UIConstants.DEFAULT_FONT_SIZE)
        return font
    
    @staticmethod
    def get_title_font():
        """获取标题字体"""
        font = QFont()
        font.setPointSize(UIConstants.TITLE_FONT_SIZE)
        font.setBold(True)
        return font
    
    @staticmethod
    def get_small_font():
        """获取小字体"""
        font = QFont()
        font.setPointSize(UIConstants.SMALL_FONT_SIZE)
        return font