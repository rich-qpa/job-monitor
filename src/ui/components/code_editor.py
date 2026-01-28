#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码编辑器组件
支持JSON格式化和语法高亮的文本编辑器
"""

import json
import re
from PyQt5.QtCore import Qt, pyqtSignal, QRect, QSize, QTimer
from PyQt5.QtGui import QPainter, QColor, QFont, QTextFormat, QTextCursor, QClipboard, QKeySequence, QTextCharFormat
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QTextEdit, QLabel, QCheckBox, QPushButton, QFrame, QApplication
from qfluentwidgets import PushButton, PrimaryPushButton, TogglePushButton, CaptionLabel, FluentIcon
from src.utils.i18n import tr
from src.utils.logger import logger


class LineNumberArea(QWidget):
    """行号显示区域"""
    
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor
    
    def sizeHint(self):
        return QSize(self.editor.line_number_area_width(), 0)
    
    def paintEvent(self, event):
        self.editor.line_number_area_paint_event(event)


class CodeEditor(QPlainTextEdit):
    """增强型代码编辑器"""
    
    text_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.line_number_area = LineNumberArea(self)
        
        # 连接信号
        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)
        self.textChanged.connect(self._on_text_changed)
        
        # 初始化设置
        self.update_line_number_area_width(0)
        self.highlight_current_line()
        
        # 设置字体
        font = QFont("Consolas", 10)
        font.setStyleHint(QFont.Monospace)
        self.setFont(font)
        
        # 设置制表符宽度
        self.setTabStopDistance(20)
        
        # 默认隐藏行号区域以避免性能问题
        self.set_line_numbers_visible(False)
        
        # JSON语法高亮规则
        self.json_patterns = {
            'string': re.compile(r'"[^"\\]*(?:\\.[^"\\]*)*"'),
            'number': re.compile(r'\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b'),
            'boolean': re.compile(r'\b(?:true|false)\b'),
            'null': re.compile(r'\bnull\b'),
            'key': re.compile(r'"[^"\\]*(?:\\.[^"\\]*)*"(?=\s*:)'),
            'brace': re.compile(r'[{}\[\]]'),
            'colon': re.compile(r':'),
            'comma': re.compile(r',')
        }
        
        # 颜色配置
        self.colors = {
            'string': QColor('#008000'),      # 绿色
            'number': QColor('#0000FF'),      # 蓝色
            'boolean': QColor('#FF6600'),     # 橙色
            'null': QColor('#FF6600'),        # 橙色
            'key': QColor('#8B0000'),         # 深红色
            'brace': QColor('#000080'),       # 深蓝色
            'colon': QColor('#000080'),       # 深蓝色
            'comma': QColor('#000080')        # 深蓝色
        }
    
    def line_number_area_width(self):
        """计算行号区域宽度"""
        digits = 1
        max_num = max(1, self.blockCount())
        while max_num >= 10:
            max_num //= 10
            digits += 1
        
        space = 3 + self.fontMetrics().horizontalAdvance('9') * digits
        return space
    
    def update_line_number_area_width(self, _):
        """更新行号区域宽度"""
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)
    
    def update_line_number_area(self, rect, dy):
        """更新行号区域"""
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)
    
    def resizeEvent(self, event):
        """重写大小调整事件"""
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))
    
    def highlight_current_line(self):
        """高亮当前行"""
        extra_selections = []
        
        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()
            line_color = QColor(Qt.yellow).lighter(160)
            selection.format.setBackground(line_color)
            selection.format.setProperty(QTextFormat.FullWidthSelection, True)
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            extra_selections.append(selection)
        
        self.setExtraSelections(extra_selections)
    
    def line_number_area_paint_event(self, event):
        """绘制行号 - 简化版本"""
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), Qt.lightGray)
        
        try:
            block = self.firstVisibleBlock()
            block_number = block.blockNumber()
            top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
            bottom = top + int(self.blockBoundingRect(block).height())
            
            while block.isValid() and top <= event.rect().bottom():
                if block.isVisible() and bottom >= event.rect().top():
                    number = str(block_number + 1)
                    painter.setPen(Qt.black)
                    painter.drawText(0, int(top), self.line_number_area.width(), self.fontMetrics().height(),
                                    Qt.AlignRight, number)
                
                block = block.next()
                top = bottom
                bottom = top + int(self.blockBoundingRect(block).height())
                block_number += 1
        except Exception:
            # 如果出现错误，简单绘制一个空区域
            pass
        
        painter.end()
    
    def _on_text_changed(self):
        """文本变化时触发信号"""
        self.text_changed.emit()
        # 延迟进行语法高亮，避免频繁刷新
        QTimer.singleShot(100, self.highlight_json_syntax)
    
    def highlight_json_syntax(self):
        """JSON语法高亮"""
        text = self.toPlainText()
        cursor = QTextCursor(self.document())
        
        # 清除所有格式
        cursor.select(QTextCursor.Document)
        cursor.setCharFormat(QTextCharFormat())
        
        # 应用语法高亮
        for pattern_type, pattern in self.json_patterns.items():
            color = self.colors.get(pattern_type, QColor(Qt.black))
            for match in pattern.finditer(text):
                cursor.setPosition(match.start())
                cursor.setPosition(match.end(), QTextCursor.KeepAnchor)
                
                fmt = QTextCharFormat()
                fmt.setForeground(color)
                if pattern_type == 'key':
                    fmt.setFontWeight(QFont.Bold)
                cursor.setCharFormat(fmt)
    
    def format_json(self):
        """格式化JSON文本"""
        try:
            text = self.toPlainText().strip()
            if not text:
                return
            
            # 尝试解析JSON
            json_data = json.loads(text)
            
            # 格式化JSON，使用缩进和排序键
            formatted_text = json.dumps(json_data, indent=2, ensure_ascii=False, sort_keys=True)
            
            # 设置格式化后的文本
            self.setPlainText(formatted_text)
            
            logger.info("code_editor", "JSON格式化成功")
        except json.JSONDecodeError as e:
            logger.warning("code_editor", f"JSON格式化失败: {e}")
            # 不显示错误，保持原样
        except Exception as e:
            logger.error("code_editor", f"JSON格式化错误: {e}")
    
    def validate_json(self):
        """验证JSON格式"""
        try:
            text = self.toPlainText().strip()
            if not text:
                return False
            
            json.loads(text)
            return True
        except json.JSONDecodeError:
            return False
        except Exception:
            return False
    
    def copy_text(self):
        """复制文本"""
        clipboard = QApplication.clipboard()
        clipboard.setText(self.textCursor().selectedText() or self.toPlainText())
    
    def paste_text(self):
        """粘贴文本"""
        clipboard = QApplication.clipboard()
        text = clipboard.text()
        if text:
            self.insertPlainText(text)
    
    def cut_text(self):
        """剪切文本"""
        self.copy_text()
        cursor = self.textCursor()
        if cursor.hasSelection():
            cursor.removeSelectedText()
    
    def select_all(self):
        """全选"""
        self.selectAll()
    
    def keyPressEvent(self, event):
        """重写按键事件，添加快捷键支持"""
        # Tab键处理
        if event.key() == Qt.Key_Tab:
            cursor = self.textCursor()
            if event.modifiers() & Qt.ShiftModifier:
                # Shift+Tab：减少缩进
                cursor.movePosition(QTextCursor.StartOfLine)
                cursor.movePosition(QTextCursor.Right, QTextCursor.MoveAnchor, 2)
                cursor.movePosition(QTextCursor.StartOfLine, QTextCursor.KeepAnchor)
                text = cursor.selectedText()
                if text.startswith("  "):
                    cursor.removeSelectedText()
                    cursor.insertText(text[2:])
            else:
                # Tab：增加缩进
                cursor.insertText("  ")
            return
        
        # Ctrl+S：格式化JSON
        if event.modifiers() & Qt.ControlModifier and event.key() == Qt.Key_S:
            self.format_json()
            return
        
        # Ctrl+D：复制当前行
        if event.modifiers() & Qt.ControlModifier and event.key() == Qt.Key_D:
            self.duplicate_line()
            return
        
        # Ctrl+C：复制
        if event.modifiers() & Qt.ControlModifier and event.key() == Qt.Key_C:
            self.copy_text()
            return
        
        # Ctrl+V：粘贴
        if event.modifiers() & Qt.ControlModifier and event.key() == Qt.Key_V:
            self.paste_text()
            return
        
        # Ctrl+X：剪切
        if event.modifiers() & Qt.ControlModifier and event.key() == Qt.Key_X:
            self.cut_text()
            return
        
        # Ctrl+A：全选
        if event.modifiers() & Qt.ControlModifier and event.key() == Qt.Key_A:
            self.select_all()
            return
        
        super().keyPressEvent(event)
    
    def duplicate_line(self):
        """复制当前行"""
        cursor = self.textCursor()
        cursor.select(QTextCursor.LineUnderCursor)
        line_text = cursor.selectedText()
        cursor.movePosition(QTextCursor.EndOfLine)
        cursor.insertText(f"\n{line_text}")
    
    def set_line_numbers_visible(self, visible):
        """设置行号可见性"""
        self.line_number_area.setVisible(visible)
        self.update_line_number_area_width(0)


class CodeEditorWidget(QWidget):
    """带工具栏的代码编辑器组件"""
    
    text_changed = pyqtSignal()
    
    def __init__(self, parent=None, language="json"):
        super().__init__(parent)
        self.language = language
        self._init_ui()
        self._connect_signals()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        
        # 工具栏
        toolbar = self._create_toolbar()
        layout.addWidget(toolbar)
        
        # 代码编辑器
        self.editor = CodeEditor(self)
        layout.addWidget(self.editor)
        
        # 状态栏
        self.status_label = CaptionLabel("")
        layout.addWidget(self.status_label)
    
    def _create_toolbar(self):
        """创建工具栏"""
        toolbar = QFrame()
        toolbar.setFrameStyle(QFrame.Box)
        toolbar.setStyleSheet("""
            QFrame {
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: #f5f5f5;
            }
        """)
        
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(10)
        
        # 格式化按钮
        self.format_button = PrimaryPushButton(tr("格式化"))
        self.format_button.setIcon(FluentIcon.FONT)
        layout.addWidget(self.format_button)
        
        # 验证按钮
        self.validate_button = PushButton(tr("验证"))
        self.validate_button.setIcon(FluentIcon.ACCEPT)
        layout.addWidget(self.validate_button)
        
        layout.addSpacing(20)
        
        # 复制按钮
        self.copy_button = PushButton(tr("复制"))
        self.copy_button.setIcon(FluentIcon.COPY)
        layout.addWidget(self.copy_button)
        
        # 粘贴按钮
        self.paste_button = PushButton(tr("粘贴"))
        self.paste_button.setIcon(FluentIcon.PASTE)
        layout.addWidget(self.paste_button)
        
        # 剪切按钮
        self.cut_button = PushButton(tr("剪切"))
        self.cut_button.setIcon(FluentIcon.CUT)
        layout.addWidget(self.cut_button)
        
        layout.addSpacing(20)
        
        # 行号开关
        self.line_numbers_check = QCheckBox(tr("显示行号"))
        self.line_numbers_check.setChecked(True)
        layout.addWidget(self.line_numbers_check)
        
        # 自动换行开关
        self.word_wrap_check = QCheckBox(tr("自动换行"))
        self.word_wrap_check.setChecked(False)
        layout.addWidget(self.word_wrap_check)
        
        layout.addStretch()
        
        return toolbar
    
    def _connect_signals(self):
        """连接信号"""
        # 编辑器信号
        self.editor.text_changed.connect(self.text_changed.emit)
        
        # 工具栏按钮信号
        self.format_button.clicked.connect(self._on_format)
        self.validate_button.clicked.connect(self._on_validate)
        self.copy_button.clicked.connect(self._on_copy)
        self.paste_button.clicked.connect(self._on_paste)
        self.cut_button.clicked.connect(self._on_cut)
        
        # 选项开关信号
        self.line_numbers_check.toggled.connect(self._on_line_numbers_toggled)
        self.word_wrap_check.toggled.connect(self._on_word_wrap_toggled)
    
    def _on_format(self):
        """格式化按钮点击事件"""
        if self.language == "json":
            self.editor.format_json()
            self.status_label.setText(tr("JSON格式化完成"))
        else:
            self.status_label.setText(tr("格式化功能暂不支持"))
    
    def _on_validate(self):
        """验证按钮点击事件"""
        if self.language == "json":
            if self.editor.validate_json():
                self.status_label.setText(tr("JSON格式正确"))
            else:
                self.status_label.setText(tr("JSON格式错误"))
        else:
            self.status_label.setText(tr("验证功能暂不支持"))
    
    def _on_copy(self):
        """复制按钮点击事件"""
        self.editor.copy_text()
        self.status_label.setText(tr("已复制到剪贴板"))
    
    def _on_paste(self):
        """粘贴按钮点击事件"""
        self.editor.paste_text()
        self.status_label.setText(tr("已粘贴文本"))
    
    def _on_cut(self):
        """剪切按钮点击事件"""
        self.editor.cut_text()
        self.status_label.setText(tr("已剪切文本"))
    
    def _on_line_numbers_toggled(self, checked):
        """行号开关切换事件"""
        self.editor.set_line_numbers_visible(checked)
    
    def _on_word_wrap_toggled(self, checked):
        """自动换行开关切换事件"""
        if checked:
            self.editor.setLineWrapMode(QPlainTextEdit.WidgetWidth)
        else:
            self.editor.setLineWrapMode(QPlainTextEdit.NoWrap)
    
    # 公共接口
    def set_text(self, text):
        """设置编辑器文本"""
        self.editor.setPlainText(text)
    
    def get_text(self):
        """获取编辑器文本"""
        return self.editor.toPlainText()
    
    def clear(self):
        """清空编辑器"""
        self.editor.clear()
    
    def set_language(self, language):
        """设置编辑器语言"""
        self.language = language
    
    def set_read_only(self, read_only):
        """设置只读模式"""
        self.editor.setReadOnly(read_only)
    
    def set_placeholder_text(self, text):
        """设置占位符文本"""
        self.editor.setPlaceholderText(text)
    
    def set_minimum_height(self, height):
        """设置最小高度"""
        self.editor.setMinimumHeight(height)
    
    def is_valid_json(self):
        """检查是否为有效JSON"""
        return self.editor.validate_json()
    
    def format_json_content(self):
        """格式化JSON内容"""
        self.editor.format_json()