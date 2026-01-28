#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HTTP通知发送器
负责发送HTTP请求通知
"""

import json

import requests

from src.utils.logger import logger
from .base_sender import BaseNotificationSender


class HTTPNotificationSender(BaseNotificationSender):
    """
    HTTP通知发送器
    用于发送HTTP请求通知
    """
    
    def send(self, notification, task, result):
        """
        发送HTTP通知
        
        Args:
            notification: 通知对象，包含HTTP通知的配置信息
            task: 任务对象，包含任务的相关信息
            result: 任务执行结果，包含是否成功、是否需要通知等信息
            
        Returns:
            bool: 通知发送是否成功
        """
        try:
            logger.info("notification", f"开始发送HTTP通知，任务: {task.name}，通知名称: {notification.name}")
            
            # 解析JSON配置
            logger.info("notification", f"解析通知配置，配置: {notification.configuration}")
            config = json.loads(notification.configuration)
            
            # 获取请求参数
            method = config.get("method", "POST")
            url = config.get("url")
            body = config.get("body", "")
            headers = config.get("headers", {})
            
            # 执行变量替换
            url = self._replace_variables(url, task, result)
            
            # 替换请求头中的变量
            replaced_headers = {}
            for key, value in headers.items():
                replaced_key = self._replace_variables(key, task, result)
                replaced_value = self._replace_variables(value, task, result)
                replaced_headers[replaced_key] = replaced_value
            
            # 替换请求体中的变量
            replaced_body = self._replace_variables(body, task, result)
            
            logger.info("notification", f"HTTP请求参数，方法: {method}，URL: {url}")
            logger.info("notification", f"HTTP请求头: {replaced_headers}")
            logger.info("notification", f"HTTP请求体: {replaced_body}")
            
            # 尝试解析body为JSON
            try:
                # 如果body是JSON格式，使用json参数发送
                body_json = json.loads(replaced_body)
                logger.info("notification", f"请求体为JSON格式，使用json参数发送")

                response = requests.request(
                    method=method,
                    url=url,
                    headers=replaced_headers,
                    json=body_json,
                    timeout=10
                )
            except json.JSONDecodeError:
                # 如果body不是JSON格式，使用data参数发送，并确保使用utf-8编码
                logger.info("notification", f"请求体不是JSON格式，使用data参数发送")
                
                response = requests.request(
                    method=method,
                    url=url,
                    headers=replaced_headers,
                    data=replaced_body.encode('utf-8'),
                    timeout=10
                )
            
            logger.info("notification", f"HTTP通知发送成功，任务: {task.name}，状态码: {response.status_code}")
            logger.info("notification", f"HTTP响应内容: {response.text}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error("notification", f"HTTP请求失败，任务: {task.name}，错误: {e}")
            return False
        except Exception as e:
            logger.error("notification", f"HTTP通知发送失败，任务: {task.name}，错误: {e}")
            return False
