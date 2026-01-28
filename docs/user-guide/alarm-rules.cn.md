# 报警规则详细说明

本文档详细介绍服务监控系统中报警规则的配置和使用方法，包括规则定义、条件设置、通知机制等核心功能。

## 概述

报警规则是连接任务执行和通知发送的桥梁，负责根据任务执行结果判断是否触发报警通知。系统提供灵活的规则配置，支持多种条件判断、变量使用和状态管理功能。

## 报警规则核心概念

### 1. 规则组成

报警规则由以下几个核心部分组成：

- **关联任务**：规则监控的目标任务
- **触发条件**：判断是否触发报警的条件表达式
- **通知配置**：报警时发送通知的配置
- **状态管理**：规则的启用/禁用状态和报警状态
- **抑制机制**：防止频繁报警的机制

### 2. 规则状态

| 状态   | 说明                             | 图标 |
| ------ | -------------------------------- | ---- |
| 启用   | 规则处于激活状态，会监控任务执行 | 🟢   |
| 禁用   | 规则处于停用状态，不会触发报警   | 🔴   |
| 报警中 | 当前处于报警状态                 | 🚨   |
| 已恢复 | 报警已恢复，等待下次触发         | ✅   |

### 3. 报警生命周期

```
任务执行 → 条件判断 → 触发报警 → 发送通知 → 报警状态 → 任务恢复 → 恢复通知 → 正常状态
```

## 触发条件配置

### 1. 基本条件类型

系统支持以下基本条件类型：

#### 执行状态条件

| 条件     | 说明               | 示例                  |
| -------- | ------------------ | --------------------- |
| 执行失败 | 任务执行失败时触发 | `status == "failure"` |
| 执行成功 | 任务执行成功时触发 | `status == "success"` |
| 执行超时 | 任务执行超时时触发 | `timeout == true`     |

#### 性能条件

| 条件     | 说明             | 示例                   |
| -------- | ---------------- | ---------------------- |
| 响应时间 | 响应时间超过阈值 | `response_time > 5000` |
| 延迟时间 | 网络延迟超过阈值 | `delay > 100`          |
| 丢包率   | 丢包率超过阈值   | `packet_loss > 10`     |

#### 自定义条件

| 条件       | 说明               | 示例                    |
| ---------- | ------------------ | ----------------------- |
| 返回值判断 | 根据任务返回值判断 | `result.code != 200`    |
| 数据验证   | 验证返回数据       | `result.data == null`   |
| 阈值比较   | 比较数值型结果     | `result.cpu_usage > 80` |

### 2. 条件表达式语法

系统使用类似 Python 的表达式语法：

#### 比较运算符

```python
# 等于
status == "failure"
result.code == 500

# 不等于
status != "success"
result.status != "healthy"

# 大于
delay > 100
response_time > 5000

# 小于
packet_loss < 5
cpu_usage < 90

# 大于等于
memory_usage >= 80

# 小于等于
free_space <= 1024
```

#### 逻辑运算符

```python
# 与运算
status == "failure" and delay > 100

# 或运算
status == "failure" or timeout == true

# 非运算
not (status == "success")

# 复杂逻辑
(status == "failure" and retry_count > 3) or (response_time > 10000)
```

#### 成员运算符

```python
# 包含
"error" in result.message
500 in result.error_codes

# 不包含
"success" not in result.message
```

### 3. 常用条件示例

#### IP 检测任务条件

```python
# 检测失败
status == "failure"

# 延迟过高
delay > 100

# 丢包严重
packet_loss > 10

# 综合条件
status == "failure" or (status == "success" and delay > 200)
```

#### 端口检测任务条件

```python
# 端口不可达
reachable == false

# 响应时间过长
response_time > 5000

# 服务不可用
service_available == false

# 复合条件
reachable == false or response_time > 10000
```

#### 脚本任务条件

```python
# 执行失败
status == "failure"

# 返回特定错误码
result.code == 500

# 数据异常
result.data == null or len(result.data) == 0

# 性能阈值
result.cpu_usage > 80 or result.memory_usage > 90

# 业务状态
result.business_status != "normal"

# 复杂业务逻辑
result.status == "error" and result.error_type == "critical"
```

## 变量使用详解

### 1. 系统变量

系统提供的预定义变量：

| 变量名               | 说明     | 示例值                |
| -------------------- | -------- | --------------------- |
| `{{task_name}}`      | 任务名称 | "服务器检测"          |
| `{{task_type}}`      | 任务类型 | "IP 检测"             |
| `{{task_id}}`        | 任务 ID  | 123                   |
| `{{execution_time}}` | 执行时间 | "2024-01-25 14:30:00" |
| `{{status}}`         | 执行状态 | "success"/"failure"   |
| `{{duration}}`       | 执行耗时 | 1250                  |
| `{{retry_count}}`    | 重试次数 | 0                     |

### 2. 任务结果变量

根据任务类型提供的特定变量：

#### IP 检测任务

```python
# 网络相关
delay              # 网络延迟
packet_loss        # 丢包率
reachable          # 是否可达

# 条件示例
delay > 100 or packet_loss > 5
reachable == false
```

#### 端口检测任务

```python
# 端口相关
reachable          # 端口是否可达
response_time      # 响应时间
service_available  # 服务是否可用

# 条件示例
reachable == false or response_time > 5000
service_available == false
```

#### 脚本任务

```python
# 脚本返回值
result             # 脚本返回的结果对象
result.status      # 返回状态
result.message     # 返回消息
result.code        # 返回代码
result.data        # 返回数据

# 条件示例
result.status == "error"
result.code >= 400
"timeout" in result.message
```

### 3. 自定义变量

在规则配置中可以使用自定义变量：

```json
{
  "threshold": "{{response_threshold}}",
  "max_retries": "{{max_attempts}}",
  "severity": "{{alert_level}}"
}
```

## 通知配置

### 1. 通知模板

报警通知使用模板系统，支持变量替换：

#### 邮件模板示例

```html
<html>
  <body>
    <h2 style="color: red;">🚨 监控报警通知</h2>
    <table border="1" style="border-collapse: collapse;">
      <tr>
        <td><strong>任务名称</strong></td>
        <td>{{task_name}}</td>
      </tr>
      <tr>
        <td><strong>执行时间</strong></td>
        <td>{{execution_time}}</td>
      </tr>
      <tr>
        <td><strong>报警原因</strong></td>
        <td>{{alert_reason}}</td>
      </tr>
      <tr>
        <td><strong>详细信息</strong></td>
        <td>{{detail_info}}</td>
      </tr>
    </table>
    <p>请及时处理！</p>
  </body>
</html>
```

#### HTTP 模板示例

```json
{
  "msgtype": "text",
  "text": {
    "content": "🚨 监控报警\n任务：{{task_name}}\n时间：{{execution_time}}\n状态：{{status}}\n详情：{{result}}"
  },
  "at": {
    "isAtAll": true
  }
}
```

### 2. 通知级别

支持设置不同的通知级别：

| 级别 | 说明                     | 响应时间      |
| ---- | ------------------------ | ------------- |
| 紧急 | 系统不可用，需要立即处理 | 立即通知      |
| 重要 | 功能受影响，需要尽快处理 | 5 分钟内通知  |
| 一般 | 轻微问题，可以延后处理   | 30 分钟内通知 |
| 提示 | 信息性通知，无需处理     | 汇总通知      |

### 3. 通知频率控制

#### 抑制机制

防止频繁报警的机制：

```python
# 抑制时间设置
"suppression": {
    "enabled": true,
    "duration": 300,  # 5 分钟内不重复报警
    "escalation": true  # 支持升级机制
}
```

#### 升级机制

报警升级策略：

```python
# 升级规则
"escalation": {
    "enabled": true,
    "levels": [
        {"delay": 0, "notify": "level1"},      # 立即通知
        {"delay": 300, "notify": "level2"},    # 5 分钟后升级
        {"delay": 900, "notify": "level3"}     # 15 分钟后升级
    ]
}
```

## 状态管理

### 1. 报警状态流转

```
正常状态 → 报警触发 → 报警中 → 报警恢复 → 正常状态
     ↑           ↓
     └───────────┘
```

### 2. 状态持久化

报警状态会持久化到数据库，确保系统重启后状态不丢失：

```json
{
  "rule_id": 123,
  "task_id": 456,
  "current_state": "alerting",
  "last_alert_time": "2024-01-25 14:30:00",
  "alert_count": 3,
  "recovery_time": null,
  "next_check_time": "2024-01-25 14:35:00"
}
```

### 3. 状态查询

支持多种方式查询报警状态：

- **实时状态**：当前所有规则的状态
- **历史状态**：规则状态变化历史
- **统计信息**：报警频率、恢复时间等统计

## 高级功能

### 1. 组合条件

支持复杂的组合条件：

```python
# 多条件组合
(status == "failure" and retry_count > 3) or (response_time > 10000)

# 时间窗口条件
(hour >= 9 and hour <= 18) and status == "failure"

# 频率条件
failure_count > 5 and time_window < 300

# 复合业务逻辑
(result.status == "error" and result.severity == "critical") or
(result.performance.degraded == true and result.load > 80)
```

### 2. 动态阈值

支持根据历史数据动态调整阈值：

```python
# 基于历史平均值的阈值
delay > (avg_delay * 1.5)  # 超过平均延迟的 1.5 倍

# 基于时间段的阈值
if hour >= 9 and hour <= 18:
    threshold = 100
else:
    threshold = 200
```

### 3. 预测性报警

基于趋势分析的预测性报警：

```python
# 趋势分析
if trend(response_time, period=3600) == "increasing":
    predict_alert = true

# 异常检测
if deviation(cpu_usage, history=24h) > 2_sigma:
    anomaly_detected = true
```

### 4. 多维度报警

支持从不同维度进行报警判断：

```python
# 多维度综合判断
dimension_score = {
    "performance": calculate_performance_score(),
    "availability": calculate_availability_score(),
    "reliability": calculate_reliability_score()
}

if dimension_score["performance"] < 0.7 or dimension_score["availability"] < 0.9:
    trigger_alert = true
```

## 报警规则管理界面

### 创建报警规则

1. 点击左侧导航栏的"报警规则"
2. 点击工具栏上的"添加规则"按钮
3. 在弹出的对话框中配置规则参数：
   - 选择关联任务
   - 设置规则名称
   - 配置触发条件
   - 选择通知配置
   - 设置抑制参数
4. 点击"测试"按钮验证规则逻辑
5. 点击"保存"按钮完成创建

### 编辑报警规则

1. 在规则列表中选择要编辑的规则
2. 点击工具栏上的"编辑"按钮，或双击该规则
3. 在编辑对话框中修改参数
4. 点击"保存"按钮保存修改

### 删除报警规则

1. 在规则列表中选择要删除的规则
2. 点击工具栏上的"删除"按钮
3. 在确认对话框中点击"确定"

### 启用/禁用规则

1. 在规则列表中选择规则
2. 点击工具栏上的"启用"或"禁用"按钮
3. 规则状态会立即更新

### 测试报警规则

1. 在规则列表中选择要测试的规则
2. 点击工具栏上的"测试"按钮
3. 系统会模拟任务执行结果，验证规则逻辑
4. 查看测试结果，确认规则配置是否正确

### 批量操作

- **批量启用**：选择多个规则，点击"启用"按钮
- **批量禁用**：选择多个规则，点击"禁用"按钮
- **批量删除**：选择多个规则，点击"删除"按钮

### 搜索和筛选

- **按名称搜索**：在搜索框中输入规则名称
- **按任务筛选**：选择关联任务进行筛选
- **按状态筛选**：按启用/禁用状态筛选
- **按报警状态筛选**：按报警中/正常状态筛选

## 最佳实践

### 1. 规则命名规范

- **清晰描述**：使用能够清晰描述报警原因的名称
- **包含任务**：在名称中包含关联任务的信息
- **体现级别**：体现报警的严重程度
- **统一格式**：保持命名格式一致

示例：

- "生产环境-API 服务-响应超时报警"
- "数据库连接-失败重试-超过阈值报警"
- "磁盘空间-使用率-超过 90% 报警"

### 2. 条件设置原则

- **避免过于敏感**：设置合理的阈值，避免误报
- **考虑业务时间**：区分工作时间与非工作时间
- **设置缓冲期**：允许短时间的异常，避免瞬时波动
- **多条件组合**：使用多个条件组合提高准确性

### 3. 通知策略优化

- **分级通知**：根据严重程度选择不同的通知方式
- **通知频率**：设置合理的抑制时间，避免频繁打扰
- **升级机制**：重要问题未及时处理时升级通知
- **通知时间**：考虑接收人的工作时间和时区

### 4. 规则维护

- **定期审查**：定期检查规则的有效性和准确性
- **性能监控**：监控规则判断的性能开销
- **效果评估**：评估规则的报警准确率和处理效率
- **持续优化**：根据实际使用情况持续优化规则

### 5. 故障排查

- **测试验证**：创建规则后进行测试验证
- **日志分析**：查看详细的规则执行日志
- **条件调试**：逐步调试复杂的条件表达式
- **回滚机制**：规则变更后支持快速回滚

## 常见问题

### Q: 规则不触发怎么办？

A: 检查以下几个方面：

1. 规则是否启用
2. 关联任务是否在执行
3. 条件表达式语法是否正确
4. 变量名称是否拼写正确
5. 阈值设置是否合理
6. 查看规则执行日志

### Q: 规则频繁误报怎么办？

A: 考虑以下优化方案：

1. 调整阈值设置，提高触发门槛
2. 增加抑制时间，避免频繁触发
3. 使用多条件组合，提高判断准确性
4. 考虑业务时间因素
5. 增加缓冲期判断

### Q: 如何设置智能的阈值？

A: 建议采用以下方法：

1. 基于历史数据分析设置阈值
2. 使用动态阈值，根据时间段调整
3. 考虑业务峰值和低谷
4. 设置多级阈值，不同级别不同处理
5. 定期审查和调整阈值

### Q: 规则太多如何管理？

A: 采用以下管理策略：

1. 按任务分组管理规则
2. 使用清晰的命名规范
3. 定期清理无效规则
4. 建立规则文档和说明
5. 使用标签分类管理

### Q: 如何实现报警升级？

A: 系统支持以下升级机制：

1. 时间升级：问题持续一段时间后升级通知
2. 级别升级：根据问题严重程度升级通知级别
3. 人员升级：通知更高级别的人员
4. 方式升级：从邮件升级到短信、电话等

## 高级配置

### 1. 条件模板库

系统提供常用的条件模板：

```python
# 网络检测模板
"network_template": {
    "name": "网络异常检测",
    "condition": "reachable == false or (delay > 100 and packet_loss > 5)",
    "description": "检测网络连接异常"
}

# 性能检测模板
"performance_template": {
    "name": "性能下降检测",
    "condition": "response_time > baseline * 2 or cpu_usage > 80",
    "description": "检测系统性能下降"
}

# 可用性检测模板
"availability_template": {
    "name": "服务不可用检测",
    "condition": "status == 'failure' or service_available == false",
    "description": "检测服务不可用"
}
```

### 2. 机器学习集成

集成机器学习算法进行智能报警：

```python
# 异常检测
if ml_anomaly_detection(task_result, model="isolation_forest"):
    trigger_alert = true

# 趋势预测
if ml_trend_prediction(metric_data, horizon=3600) == "alert_worthy":
    predictive_alert = true
```

### 3. 业务规则引擎

支持复杂的业务规则配置：

```python
# 业务规则定义
business_rules = {
    "high_priority_services": {
        "condition": "task_name in ['payment-api', 'user-auth'] and status == 'failure'",
        "action": "immediate_escalation"
    },
    "maintenance_window": {
        "condition": "current_time in maintenance_schedule",
        "action": "suppress_alert"
    }
}
```

## 更新日志

### v1.0.0

- 支持多种条件类型和表达式
- 变量替换功能
- 通知模板系统
- 状态管理和持久化
- 抑制和升级机制

### 计划功能

- 条件模板库
- 机器学习集成
- 业务规则引擎
- 多维度报警
- 预测性报警
- 智能阈值调整
