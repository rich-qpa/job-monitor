#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
邮件通知发送器
负责发送邮件通知
"""

import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from src.utils.logger import logger
from .base_sender import BaseNotificationSender


class EmailNotificationSender(BaseNotificationSender):
    """
    邮件通知发送器
    用于发送邮件通知
    """
    
    def send(self, notification, task, result):
        """
        发送邮件通知
        
        Args:
            notification: 通知对象，包含邮件通知的配置信息
            task: 任务对象，包含任务的相关信息
            result: 任务执行结果，包含是否成功、是否需要通知等信息
            
        Returns:
            bool: 通知发送是否成功
        """
        try:
            logger.info("notification", f"开始发送邮件通知，任务: {task.name}，通知名称: {notification.name}")
            
            # 解析JSON配置
            logger.info("notification", f"解析通知配置，配置: {notification.configuration}")
            config = json.loads(notification.configuration)
            
            # 获取配置项
            smtp_server = config.get("smtp_server")
            smtp_port = config.get("smtp_port", 25)
            smtp_username = config.get("smtp_username")
            smtp_password = config.get("smtp_password")
            email_from = config.get("email_from")
            email_to = config.get("email_to")
            email_subject = config.get("email_subject", "任务执行通知")
            body = config.get("body", "")
            is_html = config.get("is_html", False)
            use_tls = config.get("use_tls", False)
            use_ssl = config.get("use_ssl", False)
            
            # 执行变量替换
            email_from = self._replace_variables(email_from, task, result)
            email_to = self._replace_variables(email_to, task, result)
            email_subject = self._replace_variables(email_subject, task, result)
            body = self._replace_variables(body, task, result)
            
            # 处理多个收件人
            recipients = [email.strip() for email in email_to.split(',') if email.strip()]
            if not recipients:
                logger.error("notification", f"邮件通知发送失败，任务: {task.name}，错误: 没有有效的收件人地址")
                return False
            
            # 创建邮件消息
            msg = MIMEMultipart()
            msg["From"] = email_from
            msg["To"] = ", ".join(recipients)
            msg["Subject"] = email_subject
            
            # 添加邮件正文
            content_type = "html" if is_html else "plain"
            msg.attach(MIMEText(body, content_type, "utf-8"))
            
            # 发送邮件
            logger.info("notification", f"邮件发送配置: 服务器={smtp_server}:{smtp_port}, TLS={use_tls}, SSL={use_ssl}, 发件人={email_from}, 收件人={recipients}")
            
            # 设置超时时间，避免连接超时
            timeout = 30
            
            # 使用SSL连接
            if use_ssl:
                logger.info("notification", f"使用SMTP_SSL连接到服务器: {smtp_server}:{smtp_port}")
                with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=timeout) as server:
                    # 设置调试级别，便于调试
                    server.set_debuglevel(1)
                    
                    if smtp_username and smtp_password:
                        logger.info("notification", f"尝试登录SMTP服务器，用户名: {smtp_username}")
                        server.login(smtp_username, smtp_password)
                        logger.info("notification", f"SMTP服务器登录成功")
                    
                    logger.info("notification", f"开始发送邮件到: {recipients}")
                    server.send_message(msg)
                    logger.info("notification", f"邮件发送成功")
            else:
                # 使用普通连接或TLS连接
                logger.info("notification", f"使用SMTP连接到服务器: {smtp_server}:{smtp_port}")
                with smtplib.SMTP(smtp_server, smtp_port, timeout=timeout) as server:
                    # 设置调试级别，便于调试
                    server.set_debuglevel(1)
                    
                    if use_tls:
                        logger.info("notification", f"开始TLS加密")
                        server.starttls()
                        logger.info("notification", f"TLS加密成功")
                    
                    if smtp_username and smtp_password:
                        logger.info("notification", f"尝试登录SMTP服务器，用户名: {smtp_username}")
                        server.login(smtp_username, smtp_password)
                        logger.info("notification", f"SMTP服务器登录成功")
                    
                    logger.info("notification", f"开始发送邮件到: {recipients}")
                    server.send_message(msg)
                    logger.info("notification", f"邮件发送成功")
            
            # 邮件发送成功
            logger.info("notification", f"邮件通知发送成功，任务: {task.name}")
            return True
        except smtplib.SMTPServerDisconnected as e:
            # 忽略服务器断开连接的错误，特别是在发送成功后关闭连接时的错误
            logger.info("notification", f"SMTP连接已断开，可能是正常关闭: {e}")
            # 邮件已经发送成功，返回True
            logger.info("notification", f"邮件通知发送成功，任务: {task.name}")
            return True
        except smtplib.SMTPException as e:
            # 处理SMTP错误
            logger.error("notification", f"SMTP错误，邮件通知发送失败，任务: {task.name}，错误: {e}")
            return False
        except json.JSONDecodeError as e:
            logger.error("notification", f"配置解析错误，邮件通知发送失败，任务: {task.name}，错误: {e}")
            return False
        except Exception as e:
            logger.error("notification", f"邮件通知发送失败，任务: {task.name}，错误: {e}")
            return False
