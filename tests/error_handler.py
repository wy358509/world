"""
错误日志记录模块
Error Handler Module
用于记录测试执行过程中的错误信息到日志文件
"""
import os
import logging
from datetime import datetime
from typing import Optional
import traceback


class ErrorLogger:
    """
    错误日志记录器类
    
    负责记录测试执行过程中的错误信息，包括错误类型、错误消息和堆栈信息
    """
    
    def __init__(self, log_dir: str = None, log_file: str = "test_errors.log"):
        """
        初始化错误日志记录器
        
        Args:
            log_dir: 日志文件存储目录，默认为 tests/logs
            log_file: 日志文件名，默认为 test_errors.log
        """
        # 设置日志目录路径
        if log_dir is None:
            # 获取当前文件所在目录，然后创建 logs 子目录
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.log_dir = os.path.join(current_dir, "logs")
        else:
            self.log_dir = log_dir
        
        # 确保日志目录存在
        os.makedirs(self.log_dir, exist_ok=True)
        
        # 日志文件完整路径
        self.log_file = os.path.join(self.log_dir, log_file)
        
        # 配置日志记录器
        self.logger = self._setup_logger()
    
    def _setup_logger(self) -> logging.Logger:
        """
        配置并返回日志记录器
        
        Returns:
            logging.Logger: 配置好的日志记录器实例
        """
        # 创建日志记录器
        logger = logging.getLogger("TestErrorLogger")
        logger.setLevel(logging.DEBUG)
        
        # 清除已有的处理器，避免重复日志
        logger.handlers.clear()
        
        # 创建文件处理器
        file_handler = logging.FileHandler(
            self.log_file,
            mode='a',
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        
        # 设置日志格式
        formatter = logging.Formatter(
            fmt='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        # 添加处理器到日志记录器
        logger.addHandler(file_handler)
        
        return logger
    
    def log_error(
        self,
        test_name: str,
        error_type: str,
        error_message: str,
        stack_trace: Optional[str] = None,
        additional_info: Optional[dict] = None
    ) -> None:
        """
        记录测试错误信息到日志文件
        
        Args:
            test_name: 测试名称
            error_type: 错误类型（如 AssertionError, AttributeError 等）
            error_message: 错误消息内容
            stack_trace: 堆栈跟踪信息，可选
            additional_info: 额外信息字典，可选
        """
        # 构建日志消息
        log_message = f"\n{'='*60}\n"
        log_message += f"测试名称: {test_name}\n"
        log_message += f"错误类型: {error_type}\n"
        log_message += f"错误消息: {error_message}\n"
        
        # 添加额外信息
        if additional_info:
            log_message += "额外信息:\n"
            for key, value in additional_info.items():
                log_message += f"  {key}: {value}\n"
        
        # 添加堆栈信息
        if stack_trace:
            log_message += f"\n堆栈跟踪:\n{stack_trace}\n"
        
        log_message += f"{'='*60}\n"
        
        # 写入日志
        self.logger.error(log_message)
    
    def log_test_start(self, test_name: str) -> None:
        """
        记录测试开始信息
        
        Args:
            test_name: 测试名称
        """
        self.logger.info(f"测试开始: {test_name}")
    
    def log_test_pass(self, test_name: str) -> None:
        """
        记录测试通过信息
        
        Args:
            test_name: 测试名称
        """
        self.logger.info(f"测试通过: {test_name}")
    
    def log_test_skip(self, test_name: str, reason: str = "") -> None:
        """
        记录测试跳过信息
        
        Args:
            test_name: 测试名称
            reason: 跳过原因
        """
        message = f"测试跳过: {test_name}"
        if reason:
            message += f" - 原因: {reason}"
        self.logger.warning(message)
    
    def get_log_content(self) -> str:
        """
        获取日志文件内容
        
        Returns:
            str: 日志文件内容
        """
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r', encoding='utf-8') as f:
                return f.read()
        return ""
    
    def clear_log(self) -> None:
        """
        清空日志文件内容
        """
        with open(self.log_file, 'w', encoding='utf-8') as f:
            f.write(f"日志已清空 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    def get_log_file_path(self) -> str:
        """
        获取日志文件完整路径
        
        Returns:
            str: 日志文件的绝对路径
        """
        return os.path.abspath(self.log_file)


# 创建全局默认实例
default_error_logger = ErrorLogger()