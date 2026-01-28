#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
国际化翻译基础文件
"""
from typing import Dict


class Translator:
    """
    翻译器类，用于管理应用程序的国际化翻译
    """
    
    def __init__(self):
        """
        初始化翻译器
        """
        self.current_language = "zh_CN"
        
        # 翻译字典
        self.translations: Dict[str, Dict[str, str]] = {
            "zh_CN": {
                # 主窗口
                "服务监控系统": "服务监控系统",
                "外部通知": "外部通知",
                "定时任务": "定时任务",
                "报警规则": "报警规则",
                "日志记录": "日志记录",
                "系统设置": "系统设置",
                "服务监控系统": "服务监控系统",
                "服务监控系统启动": "服务监控系统启动",
                "显示主窗口": "显示主窗口",
                "退出": "退出",
                
                # 设置页面
                "管理系统级别的配置选项": "管理系统级别的配置选项",
                "最大日志数量": "最大日志数量",
                "设置系统中保存的最大日志记录条数": "设置系统中保存的最大日志记录条数",
                "选择文件夹": "选择文件夹",
                "运行目录": "运行目录",
                "语言设置": "语言设置",
                "选择应用程序显示语言": "选择应用程序显示语言",
                "简体中文": "简体中文",
                "English": "English",
                "保存设置": "保存设置",
                "重置为默认值": "重置为默认值",
                "提示": "提示",
                "语言设置已保存": "语言设置已保存",
                "保存成功": "保存成功",
                "设置已保存": "设置已保存",
                "保存失败": "保存失败",
                "保存设置时发生错误": "保存设置时发生错误",
                "确认重置": "确认重置",
                "确定要将所有设置重置为默认值吗？": "确定要将所有设置重置为默认值吗？",
                "重置成功": "重置成功",
                "设置已重置为默认值": "设置已重置为默认值",
                
                # 通知页面
                "外部通知管理": "外部通知管理",
                "管理用于发送通知的外部服务配置": "管理用于发送通知的外部服务配置",
                "添加通知": "添加通知",
                "名称": "名称",
                "通知类型": "通知类型",
                "描述": "描述",
                "配置摘要": "配置摘要",
                "创建时间": "创建时间",
                "操作": "操作",
                "HTTP通知": "HTTP通知",
                "邮件通知": "邮件通知",
                "编辑": "编辑",
                "删除": "删除",
                "删除确认": "删除确认",
                "确定要删除通知 '': '' 吗？": "确定要删除通知 '{0}' 吗？",
                "错误": "错误",
                "删除通知失败": "删除通知失败",
                "添加通知成功": "添加通知成功",
                "编辑外部通知": "编辑外部通知",
                "编辑通知成功": "编辑通知成功",
                "加载通知列表成功": "加载通知列表成功",
                "加载通知列表失败": "加载通知列表失败",
                
                # 任务页面
                "定时任务管理": "定时任务管理",
                "管理各种类型的定时监控任务": "管理各种类型的定时监控任务",
                "添加任务": "添加任务",
                "类型": "类型",
                "Cron表达式": "Cron表达式",
                "状态": "状态",
                "检查服务器状态": "检查服务器状态",
                "IP检测": "IP检测",
                "IPort检测": "IPort检测",
                "执行脚本": "执行脚本",
                "*/5 * * * *": "*/5 * * * *",
                "启用": "启用",
                "禁用": "禁用",
                "端口连通性检查": "端口连通性检查",
                "IPort检测": "IPort检测",
                "0 */1 * * *": "0 */1 * * *",
                "编辑任务": "编辑任务",
                "编辑定时任务": "编辑定时任务",
                "修改定时监控任务配置": "修改定时监控任务配置",
                "确定要删除任务 '': '' 吗？": "确定要删除任务 '{0}' 吗？",
                "删除任务失败": "删除任务失败",
                "添加任务成功": "添加任务成功",
                "编辑任务成功": "编辑任务成功",
                "删除任务成功": "删除任务成功",
                "切换任务状态失败": "切换任务状态失败",
                "任务 ': '' '': ''成功": "任务 '{0}' {1}成功",
                "加载任务列表失败": "加载任务列表失败",
                
                # 报警规则页面
                "报警规则管理": "报警规则管理",
                "管理任务的报警规则和通知设置": "管理任务的报警规则和通知设置",
                "添加报警规则": "添加报警规则",
                "刷新": "刷新",
                "开启自动刷新": "开启自动刷新",
                "关闭自动刷新": "关闭自动刷新",
                "关联任务": "关联任务",
                "关联通知": "关联通知",
                "抑制类型": "抑制类型",
                "抑制状态": "抑制状态",
                "报警状态": "报警状态",
                "上次报警时间": "上次报警时间",
                "重复报警": "重复报警",
                "自动抑制": "自动抑制",
                "已抑制": "已抑制",
                "正常": "正常",
                "alarm": "告警",
                "recovered": "已恢复",
                "normal": "正常",
                "无": "无",
                "已关闭报警规则自动刷新": "已关闭报警规则自动刷新",
                "已开启报警规则自动刷新": "已开启报警规则自动刷新",
                "切换自动刷新状态失败": "切换自动刷新状态失败",
                "切换抑制状态失败": "切换抑制状态失败",
                "抑制状态已'': ''": "抑制状态已{0}",
                "确定要删除报警规则 '': '' 吗？": "确定要删除报警规则 '{0}' 吗？",
                "删除报警规则失败": "删除报警规则失败",
                "添加报警规则成功": "添加报警规则成功",
                "编辑报警规则成功": "编辑报警规则成功",
                "加载报警规则列表失败": "加载报警规则列表失败",
                
                # 日志页面
                "查看系统运行日志和任务执行记录": "查看系统运行日志和任务执行记录",
                "全部类型": "全部类型",
                "任务执行": "任务执行",
                "系统": "系统",
                "全部级别": "全部级别",
                "INFO": "INFO",
                "ERROR": "ERROR",
                "WARNING": "WARNING",
                "搜索日志内容...": "搜索日志内容...",
                "搜索": "搜索",
                "刷新日志": "刷新日志",
                "清除日志": "清除日志",
                "时间": "时间",
                "级别": "级别",
                "消息": "消息",
                "首页": "首页",
                "上一页": "上一页",
                "第 ': ' / ': ' 页": "第 {0} / {1} 页",
                "下一页": "下一页",
                "末页": "末页",
                "每页": "每页",
                "条": "条",
                "确认清除日志": "确认清除日志",
                "确定要清除所有日志记录吗？此操作不可恢复。": "确定要清除所有日志记录吗？此操作不可恢复。",
                "清除日志失败": "清除日志失败",
                "成功清除 ': ' 条日志记录": "成功清除 {0} 条日志记录",
                
                # 通知编辑对话框
                "请输入通知名称": "请输入通知名称",
                "通知名称": "通知名称",
                "通知描述": "通知描述",
                "请输入通知描述（可选）": "请输入通知描述（可选）",
                "请求方法": "请求方法",
                "请输入请求URL": "请输入请求URL",
                "请求URL": "请求URL",
                "例如: https://example.com/api/notify": "例如: https://example.com/api/notify",
                "请求头配置": "请求头配置",
                "Key": "Key",
                "Value": "Value",
                "添加请求头": "添加请求头",
                "删除请求头": "删除请求头",
                "请求体配置": "请求体配置",
                "JSON格式的请求体，支持变量替换（使用{variable_name}格式）": "JSON格式的请求体，支持变量替换（使用{variable_name}格式）",
                "例如: {\"message\": \"{task_name} 任务执行失败\"}": "例如: {\"message\": \"{task_name} 任务执行失败\"}",
                "SMTP服务器": "SMTP服务器",
                "例如: smtp.example.com": "例如: smtp.example.com",
                "SMTP端口": "SMTP端口",
                "SMTP用户名": "SMTP用户名",
                "请输入SMTP用户名": "请输入SMTP用户名",
                "SMTP密码": "SMTP密码",
                "请输入SMTP密码": "请输入SMTP密码",
                "发件人邮箱": "发件人邮箱",
                "例如: sender@example.com": "例如: sender@example.com",
                "收件人邮箱": "收件人邮箱",
                "例如: recipient@example.com": "例如: recipient@example.com",
                "邮件主题": "邮件主题",
                "例如: 任务执行通知": "例如: 任务执行通知",
                "邮件内容": "邮件内容",
                "邮件内容，支持变量替换（使用{variable_name}格式）": "邮件内容，支持变量替换（使用{variable_name}格式）",
                "例如: 任务 {task_name} 执行失败，请查看详情。": "例如: 任务 {task_name} 执行失败，请查看详情。",
                "使用SSL": "使用SSL",
                "使用TLS": "使用TLS",
                "HTML邮件": "HTML邮件",
                "测试通知": "测试通知",
                "测试成功": "测试成功",
                "测试失败": "测试失败",
                "无法发送HTTP测试通知，请检查配置": "无法发送HTTP测试通知，请检查配置",
                "发送HTTP测试通知失败": "发送HTTP测试通知失败",
                "测试通知出错": "测试通知出错",
                "HTTP测试通知发送成功": "HTTP测试通知发送成功",
                "无法获取响应": "无法获取响应",
                "邮件测试通知配置已验证": "邮件测试通知配置已验证",
                "SMTP服务器: {self.smtp_server_edit.text()}:{self.smtp_port_spin.value()}\n\n发件人: {self.email_from_edit.text()}\n\n收件人: {self.email_to_edit.text()}\n\n主题: {self.email_subject_edit.text()}\n\n邮件内容已准备好，实际发送功能将在后续实现。": "SMTP服务器: {self.smtp_server_edit.text()}:{self.smtp_port_spin.value()}\n\n发件人: {self.email_from_edit.text()}\n\n收件人: {self.email_to_edit.text()}\n\n主题: {self.email_subject_edit.text()}\n\n邮件内容已准备好，实际发送功能将在后续实现。",
                "取消": "取消",
                "确认": "确认",
                "添加通知": "添加通知",
                "编辑通知": "编辑通知",
                "添加外部通知": "添加外部通知",
                "配置用于发送通知的外部服务": "配置用于发送通知的外部服务",
                
                # 报警规则编辑对话框
                "请输入报警规则名称": "请输入报警规则名称",
                "规则名称": "规则名称",
                "请输入规则描述（可选）": "请输入规则描述（可选）",
                "规则描述": "规则描述",
                "组间逻辑关系：": "组间逻辑关系：",
                "添加条件组": "添加条件组",
                "条件组 {group_index + 1}": "条件组 {group_index + 1}",
                "组内逻辑关系：": "组内逻辑关系：",
                "删除组": "删除组",
                "条件列表：": "条件列表：",
                "添加条件": "添加条件",
                "表达式：": "表达式：",
                "例如：variables.ip == '127.0.0.1' and variables.max_delay > 500": "例如：variables.ip == '127.0.0.1' and variables.max_delay > 500",
                "删除": "删除",
                "规则变量": "规则变量",
                "变量名": "变量名",
                "变量值": "变量值",
                "添加变量行": "添加变量行",
                "删除变量行": "删除变量行",
                "配置报警规则的条件组，支持组内和组间的逻辑关系": "配置报警规则的条件组，支持组内和组间的逻辑关系",
                
                # 任务编辑对话框
                "请输入任务名称": "请输入任务名称",
                "任务名称": "任务名称",
                "请输入任务描述（可选）": "请输入任务描述（可选）",
                "任务类型": "任务类型",
                "例如: */5 * * * *": "例如: */5 * * * *",
                "失败重试次数": "失败重试次数",
                "启用任务": "启用任务",
                "任务配置": "任务配置",
                "IP检测配置": "IP检测配置",
                "请输入IP地址": "请输入IP地址",
                "IP地址": "IP地址",
                "例如: 192.168.1.1": "例如: 192.168.1.1",
                "最大延迟(毫秒)": "最大延迟(毫秒)",
                "IPort检测配置": "IPort检测配置",
                "端口号": "端口号",
                "执行脚本配置": "执行脚本配置",
                "可选，要执行的方法名": "可选，要执行的方法名",
                "方法名": "方法名",
                "请输入Python脚本": "请输入Python脚本",
                "脚本内容": "脚本内容",
                "开始时间（可选）": "开始时间（可选）",
                "结束时间（可选）": "结束时间（可选）",
                "编辑任务": "编辑任务",
                "添加任务": "添加任务",
                "编辑定时任务": "编辑定时任务",
                "修改定时监控任务配置": "修改定时监控任务配置",
                "添加定时任务": "添加定时任务",
                "配置新的定时监控任务": "配置新的定时监控任务",
                
                # 分类相关
                "category": {
                    "task": "任务分类",
                    "alarm_rule": "报警规则分类",
                    "notification": "通知分类",
                    "all": "全部分类",
                    "uncategorized": "未分类"
                }
            },
            "en_US": {
                # 主窗口
                "服务监控系统": "Service Monitoring System",
                "外部通知": "External Notifications",
                "定时任务": "Scheduled Tasks",
                "报警规则": "Alarm Rules",
                "日志记录": "Log Records",
                "系统设置": "System Settings",
                "服务监控系统": "External Service Monitoring System",
                "服务监控系统启动": "External Service Monitoring System started",
                "显示主窗口": "Show Main Window",
                "退出": "Exit",
                
                # 设置页面
                "管理系统级别的配置选项": "Manage system-level configuration options",
                "最大日志数量": "Maximum Logs",
                "设置系统中保存的最大日志记录条数": "Set the maximum number of log records to keep in the system",
                "选择文件夹": "Select Folder",
                "运行目录": "Working Directory",
                "语言设置": "Language Settings",
                "选择应用程序显示语言": "Select application display language",
                "简体中文": "Simplified Chinese",
                "English": "English",
                "保存设置": "Save Settings",
                "重置为默认值": "Reset to Default",
                "提示": "Tip",
                "语言设置已保存": "Language settings saved",
                "保存成功": "Save Successful",
                "设置已保存": "Settings Saved",
                "保存失败": "Save Failed",
                "保存设置时发生错误": "An error occurred while saving settings",
                "确认重置": "Confirm Reset",
                "确定要将所有设置重置为默认值吗？": "Are you sure you want to reset all settings to default values?",
                "重置成功": "Reset Successful",
                "设置已重置为默认值": "Settings have been reset to default values",
                
                # 通知页面
                "外部通知管理": "External Notification Management",
                "管理用于发送通知的外部服务配置": "Manage external service configurations for sending notifications",
                "添加通知": "Add Notification",
                "名称": "Name",
                "通知类型": "Notification Type",
                "描述": "Description",
                "配置摘要": "Config Summary",
                "创建时间": "Created At",
                "操作": "Action",
                "HTTP通知": "HTTP Notification",
                "邮件通知": "Email Notification",
                "编辑": "Edit",
                "删除": "Delete",
                "删除确认": "Delete Confirmation",
                "确定要删除通知 '': '' 吗？": "Are you sure you want to delete notification '{0}'?",
                "错误": "Error",
                "删除通知失败": "Failed to delete notification",
                "添加通知成功": "Successfully added notification",
                "编辑外部通知": "Edit External Notification",
                "编辑通知成功": "Successfully edited notification",
                "加载通知列表成功": "Successfully loaded notification list",
                "加载通知列表失败": "Failed to load notification list",
                
                # 任务页面
                "定时任务管理": "Scheduled Task Management",
                "管理各种类型的定时监控任务": "Manage various types of scheduled monitoring tasks",
                "添加任务": "Add Task",
                "类型": "Type",
                "Cron表达式": "Cron Expression",
                "状态": "Status",
                "检查服务器状态": "Check Server Status",
                "IP检测": "IP Check",
                "IPort检测": "IPort Check",
                "执行脚本": "Execute Script",
                "*/5 * * * *": "*/5 * * * *",
                "启用": "Enabled",
                "禁用": "Disabled",
                "端口连通性检查": "Port Connectivity Check",
                "IPort检测": "IPort Check",
                "0 */1 * * *": "0 */1 * * *",
                "编辑任务": "Edit Task",
                "编辑定时任务": "Edit Scheduled Task",
                "修改定时监控任务配置": "Modify scheduled monitoring task configuration",
                "确定要删除任务 '': '' 吗？": "Are you sure you want to delete task '{0}'?",
                "删除任务失败": "Failed to delete task",
                "添加任务成功": "Successfully added task",
                "编辑任务成功": "Successfully edited task",
                "删除任务成功": "Successfully deleted task",
                "切换任务状态失败": "Failed to toggle task status",
                "任务 ': '' '': ''成功": "Task '{0}' {1} successfully",
                "加载任务列表失败": "Failed to load task list",
                
                # 报警规则页面
                "报警规则管理": "Alarm Rule Management",
                "管理任务的报警规则和通知设置": "Manage task alarm rules and notification settings",
                "添加报警规则": "Add Alarm Rule",
                "刷新": "Refresh",
                "开启自动刷新": "Enable Auto Refresh",
                "关闭自动刷新": "Disable Auto Refresh",
                "关联任务": "Associated Task",
                "关联通知": "Associated Notification",
                "抑制类型": "Suppression Type",
                "抑制状态": "Suppression Status",
                "报警状态": "Alarm Status",
                "上次报警时间": "Last Alarm Time",
                "重复报警": "Repeat Alarm",
                "自动抑制": "Auto Suppress",
                "已抑制": "Suppressed",
                "正常": "Normal",
                "alarm": "Alarm",
                "recovered": "Recovered",
                "normal": "Normal",
                "无": "None",
                "已关闭报警规则自动刷新": "Alarm rule auto refresh disabled",
                "已开启报警规则自动刷新": "Alarm rule auto refresh enabled",
                "切换自动刷新状态失败": "Failed to toggle auto refresh status",
                "切换抑制状态失败": "Failed to toggle suppression status",
                "抑制状态已'': ''": "Suppression status has been {0}",
                "确定要删除报警规则 '': '' 吗？": "Are you sure you want to delete alarm rule '{0}'?",
                "删除报警规则失败": "Failed to delete alarm rule",
                "添加报警规则成功": "Successfully added alarm rule",
                "编辑报警规则成功": "Successfully edited alarm rule",
                "加载报警规则列表失败": "Failed to load alarm rule list",
                
                # 日志页面
                "查看系统运行日志和任务执行记录": "View system operation logs and task execution records",
                "全部类型": "All Types",
                "任务执行": "Task Execution",
                "系统": "System",
                "全部级别": "All Levels",
                "INFO": "INFO",
                "ERROR": "ERROR",
                "WARNING": "WARNING",
                "搜索日志内容...": "Search log content...",
                "搜索": "Search",
                "刷新日志": "Refresh Logs",
                "清除日志": "Clear Logs",
                "时间": "Time",
                "级别": "Level",
                "消息": "Message",
                "首页": "First Page",
                "上一页": "Previous Page",
                "第 ': ' / ': ' 页": "Page {0} / {1}",
                "下一页": "Next Page",
                "末页": "Last Page",
                "每页": "Per Page",
                "条": "Items",
                "确认清除日志": "Confirm Clear Logs",
                "确定要清除所有日志记录吗？此操作不可恢复。": "Are you sure you want to clear all log records? This operation is irreversible.",
                "清除日志失败": "Failed to clear logs",
                "成功清除 ': ' 条日志记录": "Successfully cleared {0} log records",
                
                # 通知编辑对话框
                "请输入通知名称": "Please enter notification name",
                "通知名称": "Notification Name",
                "通知描述": "Notification Description",
                "请输入通知描述（可选）": "Please enter notification description (optional)",
                "请求方法": "Request Method",
                "请输入请求URL": "Please enter request URL",
                "请求URL": "Request URL",
                "例如: https://example.com/api/notify": "e.g. https://example.com/api/notify",
                "请求头配置": "Request Headers Configuration",
                "Key": "Key",
                "Value": "Value",
                "添加请求头": "Add Request Header",
                "删除请求头": "Delete Request Header",
                "请求体配置": "Request Body Configuration",
                "JSON格式的请求体，支持变量替换（使用{variable_name}格式）": "JSON format request body, supports variable substitution (using {variable_name} format)",
                "例如: {\"message\": \"{task_name} 任务执行失败\"}": "e.g. {\"message\": \"Task {task_name} failed\"}",
                "SMTP服务器": "SMTP Server",
                "例如: smtp.example.com": "e.g. smtp.example.com",
                "SMTP端口": "SMTP Port",
                "SMTP用户名": "SMTP Username",
                "请输入SMTP用户名": "Please enter SMTP username",
                "SMTP密码": "SMTP Password",
                "请输入SMTP密码": "Please enter SMTP password",
                "发件人邮箱": "Sender Email",
                "例如: sender@example.com": "e.g. sender@example.com",
                "收件人邮箱": "Recipient Email",
                "例如: recipient@example.com": "e.g. recipient@example.com",
                "邮件主题": "Email Subject",
                "例如: 任务执行通知": "e.g. Task Execution Notification",
                "邮件内容": "Email Content",
                "邮件内容，支持变量替换（使用{variable_name}格式）": "Email content, supports variable substitution (using {variable_name} format)",
                "例如: 任务 {task_name} 执行失败，请查看详情。": "e.g. Task {task_name} failed, please check details.",
                "使用SSL": "Use SSL",
                "使用TLS": "Use TLS",
                "HTML邮件": "HTML Email",
                "测试通知": "Test Notification",
                "测试成功": "Test Successful",
                "测试失败": "Test Failed",
                "无法发送HTTP测试通知，请检查配置": "Failed to send HTTP test notification, please check configuration",
                "发送HTTP测试通知失败": "Failed to send HTTP test notification",
                "测试通知出错": "Test notification error",
                "HTTP测试通知发送成功": "HTTP test notification sent successfully",
                "无法获取响应": "Failed to get response",
                "邮件测试通知配置已验证": "Email test notification configuration verified",
                "SMTP服务器: {self.smtp_server_edit.text()}:{self.smtp_port_spin.value()}\n\n发件人: {self.email_from_edit.text()}\n\n收件人: {self.email_to_edit.text()}\n\n主题: {self.email_subject_edit.text()}\n\n邮件内容已准备好，实际发送功能将在后续实现。": "SMTP Server: {self.smtp_server_edit.text()}:{self.smtp_port_spin.value()}\n\nSender: {self.email_from_edit.text()}\n\nRecipient: {self.email_to_edit.text()}\n\nSubject: {self.email_subject_edit.text()}\n\nEmail content is ready, actual sending functionality will be implemented later.",
                "取消": "Cancel",
                "确认": "Confirm",
                "添加通知": "Add Notification",
                "编辑通知": "Edit Notification",
                "添加外部通知": "Add External Notification",
                "配置用于发送通知的外部服务": "Configure external service for sending notifications",
                
                # 报警规则编辑对话框
                "请输入报警规则名称": "Please enter alarm rule name",
                "规则名称": "Rule Name",
                "请输入规则描述（可选）": "Please enter rule description (optional)",
                "规则描述": "Rule Description",
                "组间逻辑关系：": "Group Logic Relationship:",
                "添加条件组": "Add Condition Group",
                "条件组 {group_index + 1}": "Condition Group {group_index + 1}",
                "组内逻辑关系：": "Group Internal Logic:",
                "删除组": "Delete Group",
                "条件列表：": "Condition List:",
                "添加条件": "Add Condition",
                "表达式：": "Expression:",
                "例如：variables.ip == '127.0.0.1' and variables.max_delay > 500": "e.g. variables.ip == '127.0.0.1' and variables.max_delay > 500",
                "删除": "Delete",
                "规则变量": "Rule Variables",
                "变量名": "Variable Name",
                "变量值": "Variable Value",
                "添加变量行": "Add Variable Row",
                "删除变量行": "Delete Variable Row",
                "配置报警规则的条件组，支持组内和组间的逻辑关系": "Configure alarm rule condition groups, supports internal and external logical relationships",
                
                # 任务编辑对话框
                "请输入任务名称": "Please enter task name",
                "任务名称": "Task Name",
                "请输入任务描述（可选）": "Please enter task description (optional)",
                "任务描述": "Task Description",
                "任务类型": "Task Type",
                "例如: */5 * * * *": "e.g. */5 * * * *",
                "失败重试次数": "Failure Retry Count",
                "启用任务": "Enable Task",
                "任务配置": "Task Configuration",
                "IP检测配置": "IP Check Configuration",
                "请输入IP地址": "Please enter IP address",
                "IP地址": "IP Address",
                "例如: 192.168.1.1": "e.g. 192.168.1.1",
                "最大延迟(毫秒)": "Maximum Delay (ms)",
                "IPort检测配置": "IPort Check Configuration",
                "端口号": "Port Number",
                "执行脚本配置": "Execute Script Configuration",
                "可选，要执行的方法名": "Optional, method name to execute",
                "方法名": "Method Name",
                "请输入Python脚本": "Please enter Python script",
                "脚本内容": "Script Content",
                "开始时间（可选）": "Start Time (optional)",
                "结束时间（可选）": "End Time (optional)",
                "编辑定时任务": "Edit Scheduled Task",
                "修改定时监控任务配置": "Modify scheduled monitoring task configuration",
                "添加定时任务": "Add Scheduled Task",
                "配置新的定时监控任务": "Configure new scheduled monitoring task",
                "编辑任务": "Edit Task",
                "添加任务": "Add Task",
                
                # 分类相关
                "category": {
                    "task": "Task Category",
                    "alarm_rule": "Alarm Rule Category",
                    "notification": "Notification Category",
                    "all": "All Categories",
                    "uncategorized": "Uncategorized"
                }
            }
        }
    
    def set_language(self, language: str):
        """
        设置当前语言
        
        Args:
            language: 语言代码，如 "zh_CN", "en_US"
        """
        if language in self.translations:
            self.current_language = language
    
    def get_current_language(self) -> str:
        """
        获取当前语言
        
        Returns:
            当前语言代码
        """
        return self.current_language
    
    def translate(self, text: str) -> str:
        """
        翻译文本
        
        Args:
            text: 需要翻译的文本
            
        Returns:
            翻译后的文本
        """
        return self.translations[self.current_language].get(text, text)


# 创建全局翻译器实例
translator = Translator()


def load_translators():
    """
    加载所有翻译文件
    这里我们使用内置的翻译字典，不需要加载外部文件
    """
    pass


def tr(text: str) -> str:
    """
    翻译函数，用于标记需要翻译的文本
    
    Args:
        text: 需要翻译的文本
        
    Returns:
        翻译后的文本
    """
    return translator.translate(text)
