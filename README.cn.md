# 服务监控系统

[English](README.en.md) | [中文](README.md)

## 项目简介

服务监控系统是一个基于 Python 开发的桌面应用，用于监控外部服务的可用性或自定义指标，并在服务异常时发送通知。

## 功能特性

### 1. 外部通知管理

- 支持 HTTP GET/POST 请求
- 自定义请求头
- JSON 请求体，支持代码编辑器
- 变量替换功能
- 支持邮件通知

### 2. 定时任务管理

- 基于 Cron 表达式的定时任务
- 支持三种任务类型：
  - IP 检测：检测指定 IP 是否可达及延迟
  - IPort 检测：检测指定 IP 和端口是否可达及延迟
  - 执行脚本：执行 Python 脚本
- 任务状态管理（启用/禁用）
- 失败重试机制
- 任务变量支持

### 3. 报警规则管理

- 与任务关联的报警规则
- 支持变量配置
- 报警状态管理
- 抑制机制

### 4. 统一日志系统

- 任务执行记录
- 通知发送记录
- 详细的执行日志

## 技术栈

- **开发语言**：Python 3.8+
- **UI 框架**：PyQt5 + PyQt-Fluent-Widgets
- **调度框架**：APScheduler
- **数据库**：SQLite
- **HTTP 请求**：requests

## 安装说明

### 1. 克隆项目

```bash
git clone https://github.com/rich-qpa/job-monitor.git
cd job-monitor
```

### 2. 创建虚拟环境

```bash
python -m virtualenv venv
```

### 3. 激活虚拟环境

```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 4. 安装依赖

```bash
pip install -r requirements.txt

# 安装 pywin32 时遇到问题，可尝试强制重装
pip install pywin32 --force-reinstall
pip install pypiwin32 pywin32-ctypes --force-reinstall
```

## 使用指南

### 1. 启动应用

```bash
python main.py
```

### 2. 创建通知

1. 点击左侧导航栏的"通知管理"
2. 点击"添加通知"按钮
3. 选择通知类型（HTTP 或邮件）
4. 配置通知参数
5. 点击"保存"按钮

### 3. 创建任务

1. 点击左侧导航栏的"任务管理"
2. 点击"添加任务"按钮
3. 填写任务名称和 Cron 表达式
4. 选择任务类型并配置参数
5. 点击"保存"按钮

### 4. 创建报警规则

1. 点击左侧导航栏的"报警规则"
2. 点击"添加规则"按钮
3. 选择关联的任务和通知
4. 配置规则变量
5. 点击"保存"按钮

### 5. 查看日志

1. 点击左侧导航栏的"日志管理"
2. 查看任务执行记录和通知发送记录
3. 可以按时间、任务名称、状态等条件筛选

## 项目结构

```
src/
├── core/                  # 核心业务逻辑
│   ├── notification_senders/  # 通知发送器
│   ├── task_executors/        # 任务执行器
│   ├── notification_sender_factory.py  # 通知发送器工厂
│   ├── task_executor_factory.py        # 任务执行器工厂
│   └── task_scheduler.py               # 任务调度器
├── database/              # 数据库相关
│   ├── daos/              # 数据访问对象
│   ├── db_manager.py      # 数据库管理器
│   └── models.py          # 数据模型
├── ui/                    # 界面相关
│   ├── dialogs/           # 对话框
│   ├── pages/             # 页面
│   └── main_window.py     # 主窗口
└── utils/                 # 工具类
    └── logger.py          # 日志工具
```

## 打包指南

### 1. 使用 PyInstaller 打包

#### 1.1 安装 PyInstaller

```bash
pip install pyinstaller

# 使用 PyInstaller 打包时，尝试强制重装
pip install pyinstaller --force-reinstall
```

#### 1.2 打包命令

```bash
# 打包为可执行文件
python build.py
```

## 文档语言切换

本项目支持中英文双语文档，可以通过以下方式切换：

### 使用脚本切换

```bash
# 切换到英文文档
python switch_language.py --to en

# 切换到中文文档
python switch_language.py --to cn

# 查看当前语言状态
python switch_language.py --status

# 查看帮助
python switch_language.py --help
```

### 手动切换

- **中文文档**：当前默认显示中文文档
- **英文文档**：查看 [README.en.md](README.en.md) 获取英文版本
- **文档目录**：docs/ 目录下所有文档都有对应的英文版本（.en.md 后缀）

### 文档结构

```
docs/
├── developer-guide/          # 开发者指南
│   ├── best-practices.md    # 最佳实践（中文）
│   ├── best-practices.en.md # 最佳实践（英文）
│   ├── development-setup.md
│   ├── development-setup.en.md
│   └── packaging-guide.md
│   └── packaging-guide.en.md
├── extension-guide/         # 扩展指南
│   ├── extending-notifications.md
│   ├── extending-notifications.en.md
│   ├── extending-tasks.md
│   └── extending-tasks.en.md
└── user-guide/             # 用户指南
    ├── alarm-rules.md
    ├── alarm-rules.en.md
    ├── notification-management.md
    ├── notification-management.en.md
    ├── task-management.md
    └── task-management.en.md
```
