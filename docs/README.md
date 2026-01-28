# 项目文档

本目录包含服务监控系统的详细文档。

## 文档结构

```
docs/
├── user-guide/           # 用户使用指南
│   ├── notification-management.md    # 通知管理详细说明
│   ├── task-management.md           # 任务管理详细说明
│   └── alarm-rules.md               # 报警规则详细说明
├── developer-guide/      # 开发者指南
│   ├── development-setup.md       # 开发环境搭建
│   ├── packaging-guide.md          # 打包发布说明
│   └── architecture/               # 架构设计文档
└── extension-guide/      # 扩展开发指南
    ├── extending-notifications.md   # 扩展新的通知类型
    └── extending-tasks.md            # 扩展新的任务类型
```

## 快速导航

### 用户指南

- [通知管理详细说明](user-guide/notification-management.md) - 了解如何配置和管理各种通知方式
- [任务管理详细说明](user-guide/task-management.md) - 学习创建和管理监控任务
- [报警规则详细说明](user-guide/alarm-rules.md) - 掌握报警规则的设置和使用

### 开发者指南

- [开发环境搭建](developer-guide/development-setup.md) - 搭建开发环境，开始贡献代码
- [打包发布说明](developer-guide/packaging-guide.md) - 了解如何打包和发布应用

### 扩展开发

- [扩展新的通知类型](extension-guide/extending-notifications.md) - 添加自定义通知方式
- [扩展新的任务类型](extension-guide/extending-tasks.md) - 添加自定义监控任务

## 项目概述

服务监控系统是一个基于 Python 开发的桌面应用，用于监控外部服务的可用性和性能，并在服务异常时发送通知。系统采用模块化设计，支持灵活扩展，提供友好的用户界面。

### 核心功能

1. **通知管理** - 支持 HTTP、邮件等多种通知方式
2. **任务管理** - 支持 IP 检测、端口检测、脚本执行等任务类型
3. **报警规则** - 灵活的报警规则配置和状态管理
4. **日志系统** - 完整的任务执行和通知发送记录

### 技术特色

- **模块化架构** - 易于扩展和维护
- **工厂模式** - 灵活的任务执行器和通知发送器管理
- **策略模式** - 支持多种任务类型和通知方式
- **国际化支持** - 支持多语言界面
